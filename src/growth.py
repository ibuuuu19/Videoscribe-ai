"""
Croissance : essai Premium 7 jours (1 par compte) + codes promo (remise en %).

Stockage : PostgreSQL si DATABASE_URL est défini (tables créées automatiquement), sinon data/growth.json.

    from src.growth import trial_used, start_trial, check_promo, consume_promo, create_promo
"""

import json
import os
import threading
from datetime import datetime, date
from pathlib import Path

_LOCK = threading.Lock()
_FILE = Path("data") / "growth.json"
_SCHEMA_OK = False


def _use_db() -> bool:
    try:
        import streamlit as st
        if st.secrets.get("DATABASE_URL"):
            return True
    except Exception:
        pass
    return bool(os.environ.get("DATABASE_URL"))


def _ensure_schema() -> None:
    global _SCHEMA_OK
    if _SCHEMA_OK:
        return
    from src.core.db import db_cursor  # type: ignore[import-not-found]
    with db_cursor() as cur:
        cur.execute("CREATE TABLE IF NOT EXISTS trials (username TEXT PRIMARY KEY, started_at TIMESTAMP DEFAULT NOW())")
        cur.execute("""CREATE TABLE IF NOT EXISTS promo_codes (
            code TEXT PRIMARY KEY, percent INT NOT NULL, max_uses INT DEFAULT 0,
            uses INT DEFAULT 0, expires DATE)""")
        cur.execute("CREATE TABLE IF NOT EXISTS promo_uses (code TEXT, username TEXT, used_at TIMESTAMP DEFAULT NOW(), PRIMARY KEY (code, username))")
    _SCHEMA_OK = True


def _load() -> dict:
    try:
        return json.loads(_FILE.read_text(encoding="utf-8"))
    except Exception:
        return {"trials": {}, "promos": {}, "uses": []}


def _save(d: dict) -> None:
    _FILE.parent.mkdir(exist_ok=True)
    _FILE.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")


def _norm(code: str) -> str:
    return "".join(str(code or "").split()).upper()[:30]


# ═══ Essai 7 jours ═══
def trial_used(user: str) -> bool:
    if _use_db():
        from src.core.db import db_cursor  # type: ignore[import-not-found]
        _ensure_schema()
        with db_cursor() as cur:
            cur.execute("SELECT 1 FROM trials WHERE username = %s", (user,))
            return cur.fetchone() is not None
    return user in _load()["trials"]


def start_trial(user: str, current_plan: str = "free", days: int = 7):
    """Active Premium pour `days` jours, une seule fois par compte. Renvoie (ok, message)."""
    if current_plan != "free":
        return False, "L'essai est réservé aux comptes gratuits."
    from src.user_manager import set_plan  # type: ignore[import-not-found]
    with _LOCK:
        if trial_used(user):
            return False, "Vous avez déjà utilisé votre essai gratuit."
        # on marque d'abord (évite le double clic), puis on active
        if _use_db():
            from src.core.db import db_cursor  # type: ignore[import-not-found]
            with db_cursor() as cur:
                cur.execute("INSERT INTO trials (username) VALUES (%s) ON CONFLICT DO NOTHING", (user,))
        else:
            d = _load(); d["trials"][user] = datetime.now().isoformat(timespec="seconds"); _save(d)
        try:
            set_plan(user, "premium", days)
        except Exception:
            return False, "Activation impossible pour le moment."
    return True, f"Essai Premium activé pour {days} jours."


# ═══ Codes promo ═══
def _get_promo(code: str):
    code = _norm(code)
    if not code:
        return None
    if _use_db():
        from src.core.db import db_cursor  # type: ignore[import-not-found]
        _ensure_schema()
        with db_cursor() as cur:
            cur.execute("SELECT code, percent, max_uses, uses, expires FROM promo_codes WHERE code = %s", (code,))
            r = cur.fetchone()
        if not r:
            return None
        exp = r[4].isoformat() if r[4] else ""
        return {"code": r[0], "percent": int(r[1]), "max_uses": int(r[2] or 0), "uses": int(r[3] or 0), "expires": exp}
    p = _load()["promos"].get(code)
    return dict(p, code=code) if p else None


def _already_used(code: str, user: str) -> bool:
    if _use_db():
        from src.core.db import db_cursor  # type: ignore[import-not-found]
        with db_cursor() as cur:
            cur.execute("SELECT 1 FROM promo_uses WHERE code = %s AND username = %s", (code, user))
            return cur.fetchone() is not None
    return any(u.get("code") == code and u.get("user") == user for u in _load()["uses"])


def check_promo(code: str, user: str = ""):
    """Renvoie (ok, pourcentage, message). Ne consomme rien."""
    p = _get_promo(code)
    if not p:
        return False, 0, "Code promo invalide."
    if p["expires"] and date.fromisoformat(p["expires"]) < date.today():
        return False, 0, "Ce code a expiré."
    if p["max_uses"] and p["uses"] >= p["max_uses"]:
        return False, 0, "Ce code n'est plus disponible."
    if user and _already_used(p["code"], user):
        return False, 0, "Vous avez déjà utilisé ce code."
    return True, p["percent"], f"Code appliqué : −{p['percent']} %"


def apply_discount(price: float, percent: int) -> float:
    return round(price * (100 - max(0, min(100, percent))) / 100, 2)


def consume_promo(code: str, user: str) -> bool:
    """À appeler UNE fois, après paiement confirmé."""
    ok, _, _ = check_promo(code, user)
    if not ok:
        return False
    code = _norm(code)
    with _LOCK:
        if _use_db():
            from src.core.db import db_cursor  # type: ignore[import-not-found]
            with db_cursor() as cur:
                cur.execute("INSERT INTO promo_uses (code, username) VALUES (%s, %s) ON CONFLICT DO NOTHING", (code, user))
                cur.execute("UPDATE promo_codes SET uses = uses + 1 WHERE code = %s", (code,))
        else:
            d = _load()
            d["uses"].append({"code": code, "user": user})
            d["promos"][code]["uses"] = d["promos"][code].get("uses", 0) + 1
            _save(d)
    return True


def create_promo(code: str, percent: int, max_uses: int = 0, expires: str = "") -> None:
    """Admin : create_promo("BIENVENUE20", 20, max_uses=100, expires="2026-12-31")."""
    code = _norm(code)
    percent = max(1, min(90, int(percent)))
    if _use_db():
        from src.core.db import db_cursor  # type: ignore[import-not-found]
        _ensure_schema()
        with db_cursor() as cur:
            cur.execute(
                """INSERT INTO promo_codes (code, percent, max_uses, uses, expires) VALUES (%s,%s,%s,0,%s)
                   ON CONFLICT (code) DO UPDATE SET percent=EXCLUDED.percent, max_uses=EXCLUDED.max_uses, expires=EXCLUDED.expires""",
                (code, percent, max_uses, expires or None))
        return
    d = _load()
    d["promos"][code] = {"percent": percent, "max_uses": max_uses, "uses": d["promos"].get(code, {}).get("uses", 0), "expires": expires}
    _save(d)