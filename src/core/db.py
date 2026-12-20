"""
Module de connexion à la base de données PostgreSQL (Supabase).

Fournit :
- get_database_url() : récupère l'URL depuis les secrets
- get_connection() : retourne une nouvelle connexion (timeout court)
- db_cursor() : context manager pour les curseurs (commit auto)
- init_db() : crée les tables depuis schema.sql
- is_db_available() : vérifie si la DB n'est pas en "circuit ouvert"

Usage:
    from src.core.db import db_cursor, init_db
    init_db()
    with db_cursor() as cur:
        cur.execute("SELECT * FROM users")
"""

import time
import threading
import streamlit as st
import psycopg
from contextlib import contextmanager
from pathlib import Path


# ═══════════════════════════════════════════════════════════════
# CIRCUIT BREAKER : évite de retenter la DB en boucle si elle est down
# ═══════════════════════════════════════════════════════════════

_DB_STATE = {
    "last_failure_ts": 0.0,
    "cooldown_sec": 20,      # 20 s au 1er échec, puis 40 / 80 / 120 s si la panne dure (évite de geler l'app à chaque tentative)
    "last_error": None,
    "fails": 0,
}
_CONNECT_LOCK = threading.Lock()   # une seule tentative de connexion à la fois ; les autres threads passent en mode dégradé


def is_db_available():
    """Retourne False si la DB est en cooldown (échec récent)."""
    elapsed = time.time() - _DB_STATE["last_failure_ts"]
    return elapsed > _DB_STATE["cooldown_sec"]


def _mark_db_failure(err):
    """Marque la DB comme 'en panne' pour déclencher le cooldown."""
    _DB_STATE["last_failure_ts"] = time.time()
    _DB_STATE["last_error"] = str(err)
    _DB_STATE["fails"] = _DB_STATE.get("fails", 0) + 1
    _DB_STATE["cooldown_sec"] = min(120, 20 * (2 ** (_DB_STATE["fails"] - 1)))


def _mark_db_success():
    """Réinitialise le circuit breaker après un succès."""
    _DB_STATE["last_failure_ts"] = 0.0
    _DB_STATE["last_error"] = None
    _DB_STATE["fails"] = 0
    _DB_STATE["cooldown_sec"] = 20


# ═══════════════════════════════════════════════════════════════
# NULL CURSOR : curseur "no-op" pour le mode dégradé
# ═══════════════════════════════════════════════════════════════

class _NullCursor:
    """
    Faux curseur en mode dégradé :
    - Lectures (SELECT) → retourne None / []  (silencieux)
    - Écritures (INSERT/UPDATE/DELETE) → lève ConnectionError
      pour que l'appelant sache que l'opération n'a PAS été faite.
    """
    description = None
    rowcount = 0

    def execute(self, query, *args, **kwargs):
        q = (query or "").strip().upper()
        if q.startswith(("INSERT", "UPDATE", "DELETE", "CREATE", "ALTER", "DROP", "TRUNCATE")):
            raise ConnectionError("DB indisponible — écriture refusée (mode dégradé)")
        return self

    def executemany(self, query, *args, **kwargs):
        return self.execute(query, *args, **kwargs)

    def fetchone(self):
        return None

    def fetchall(self):
        return []

    def fetchmany(self, size=None):
        return []

    def __iter__(self):
        return iter([])

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def close(self):
        pass

    def commit(self):
        pass

    def rollback(self):
        pass

# ═══════════════════════════════════════════════════════════════
# CONNEXION
# ═══════════════════════════════════════════════════════════════

def get_database_url():
    """Récupère l'URL de connexion depuis les secrets Streamlit ou secrets.toml."""
    try:
        url = st.secrets.get("DATABASE_URL")
        if url:
            return url
    except Exception:
        pass

    try:
        import tomli
        secrets_path = Path(".streamlit/secrets.toml")
        if secrets_path.exists():
            with open(secrets_path, "rb") as f:
                url = tomli.load(f).get("DATABASE_URL")
                if url:
                    return url
    except Exception:
        pass

    raise RuntimeError(
        "DATABASE_URL non configurée. "
        "Ajoute-la dans .streamlit/secrets.toml ou dans les secrets Streamlit Cloud."
    )


def get_connection():
    """Retourne une connexion PostgreSQL fraîche avec IPv4 forcé + retry."""
    import socket
    
    _orig = socket.getaddrinfo
    def _ipv4_only(host, *args, **kwargs):
        return [a for a in _orig(host, *args, **kwargs) if a[0] == socket.AF_INET]
    
    url = get_database_url()
    last_err = None
    
    try:
        socket.getaddrinfo = _ipv4_only
        for attempt in range(2):
            try:
                conn = psycopg.connect(
                    url,
                    connect_timeout=5,
                    prepare_threshold=None,
                    # keep-alive TCP : évite que le pooler Supabase / le Wi-Fi coupe une connexion « silencieuse »
                    keepalives=1, keepalives_idle=30, keepalives_interval=10, keepalives_count=3,
                )
                print(f"[db] ✅ Connexion OK (tentative {attempt+1})")
                return conn
            except Exception as e:
                last_err = e
                print(f"[db] ❌ Tentative {attempt+1} échouée: {type(e).__name__}")
                if attempt == 0:
                    import time
                    time.sleep(0.5)
    finally:
        socket.getaddrinfo = _orig   # ← Toujours restaurer
    
    raise last_err        # type: ignore


@contextmanager
def db_cursor():
    # ── DB en cooldown → mode dégradé ──
    if not is_db_available():
        elapsed = time.time() - _DB_STATE["last_failure_ts"]
        print(f"[db] Cooldown ({elapsed:.0f}s/{_DB_STATE['cooldown_sec']}s) → NullCursor")
        yield _NullCursor()
        return

    # ── Connexion : si elle échoue → mode dégradé (circuit breaker) ──
    # Quand la base est déjà en panne, un seul thread tente de se reconnecter ; les autres (fragments, sondages…)
    # passent aussitôt en mode dégradé au lieu d'attendre chacun 10 s. Base saine : aucune limite.
    locked = False
    if _DB_STATE.get("fails", 0) > 0:
        if not _CONNECT_LOCK.acquire(blocking=False):
            yield _NullCursor()
            return
        locked = True
    try:
        conn = get_connection()
    except Exception as e:
        _mark_db_failure(e)
        print(f"[db] Connexion impossible ({type(e).__name__}) → mode dégradé (nouvel essai dans {_DB_STATE['cooldown_sec']} s)")
        yield _NullCursor()
        return
    finally:
        if locked:
            _CONNECT_LOCK.release()

    # ── Requête : une erreur dans le corps du `with` doit être PROPAGÉE à l'appelant.
    #    (Avant, on faisait un 2e `yield` dans le except, ce qui provoque
    #     « generator didn't stop after throw() » et masque la vraie erreur.) ──
    try:
        with conn.cursor() as cur:
            yield cur
        conn.commit()
        _mark_db_success()
    except Exception as e:
        try:
            conn.rollback()
        except Exception:
            pass
        if isinstance(e, (psycopg.OperationalError, ConnectionError, TimeoutError, OSError)):
            print(f"[db] Connexion coupée pendant la requête ({type(e).__name__}) : {e}")
        raise
    finally:
        try:
            conn.close()
        except Exception:
            pass


def read_retry(fn, tries: int = 3):
    """Exécute une lecture `fn()` (qui ouvre son propre db_cursor) et la rejoue si la connexion a été coupée en route."""
    last = None
    for i in range(tries):
        try:
            return fn()
        except (psycopg.OperationalError, ConnectionError, TimeoutError, OSError) as e:
            last = e
            print(f"[db] lecture interrompue ({type(e).__name__}), nouvel essai {i + 1}/{tries}")
            time.sleep(0.4 * (i + 1))
    raise last  # type: ignore


def init_db():
    """Crée les tables si elles n'existent pas (idempotent)."""
    schema_path = Path(__file__).parent / "schema.sql"
    if not schema_path.exists():
        raise FileNotFoundError(f"schema.sql introuvable : {schema_path}")

    schema_sql = schema_path.read_text(encoding="utf-8")

    with db_cursor() as cur:
        cur.execute(schema_sql)  # type: ignore

    if is_db_available():
        print("✅ Base de données initialisée (tables créées si absentes)")


def health_check():
    """Vérifie que la connexion DB est opérationnelle."""
    try:
        with db_cursor() as cur:
            cur.execute("SELECT 1")
            result = cur.fetchone()
        return result is not None
    except Exception as e:
        print(f"❌ Health check DB échoué : {e}")
        return False