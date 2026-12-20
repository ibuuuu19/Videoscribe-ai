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


def _tn(key: str, default: str, **kw) -> str:
    """Message traduit (src.ui.i18n_new) ; texte français par défaut si le module est indisponible (tests, scripts)."""
    try:
        from src.ui.i18n_new import TN  # type: ignore[import-not-found]
        out = TN(key, **kw)
        return default.format(**kw) if out == key else out
    except Exception:
        return default.format(**kw) if kw else default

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
        cur.execute("CREATE TABLE IF NOT EXISTS reminders (username TEXT, rkey TEXT, sent_at TIMESTAMP DEFAULT NOW(), PRIMARY KEY (username, rkey))")
        cur.execute("CREATE TABLE IF NOT EXISTS promo_uses (code TEXT, username TEXT, used_at TIMESTAMP DEFAULT NOW(), PRIMARY KEY (code, username))")
    _SCHEMA_OK = True


def _load() -> dict:
    try:
        return json.loads(_FILE.read_text(encoding="utf-8"))
    except Exception:
        return {"trials": {}, "promos": {}, "uses": [], "reminders": []}


def _save(d: dict) -> None:
    _FILE.parent.mkdir(exist_ok=True)
    _FILE.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")


def _safe(default):
    """Décorateur : si la base est coupée / en mode dégradé, on renvoie `default` au lieu de planter la page."""
    import functools

    def deco(fn):
        @functools.wraps(fn)
        def wrapper(*a, **k):
            try:
                return fn(*a, **k)
            except Exception as e:   # ConnectionError (mode dégradé), psycopg.OperationalError, timeout…
                print(f"[growth] {fn.__name__} ignoré ({type(e).__name__}: {str(e)[:80]})")
                return default(*a, **k) if callable(default) else default
        return wrapper
    return deco



def _norm(code: str) -> str:
    return "".join(str(code or "").split()).upper()[:30]


# ═══ Essai 7 jours ═══
@_safe(True)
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
        return False, _tn("n_trial_free_only", "L'essai est réservé aux comptes gratuits.")
    from src.user_manager import set_plan  # type: ignore[import-not-found]
    with _LOCK:
        if _use_db():
            try:
                from src.core.db import is_db_available  # type: ignore[import-not-found]
                if not is_db_available():
                    return False, _tn("n_trial_fail", "Activation impossible pour le moment.")
            except Exception:
                pass
        if trial_used(user):
            return False, _tn("n_trial_used", "Vous avez déjà utilisé votre essai gratuit.")
        # on marque d'abord (évite le double clic), puis on active
        if _use_db():
            from src.core.db import db_cursor  # type: ignore[import-not-found]
            try:
                with db_cursor() as cur:
                    cur.execute("INSERT INTO trials (username) VALUES (%s) ON CONFLICT DO NOTHING", (user,))
            except Exception:
                return False, _tn("n_trial_fail", "Activation impossible pour le moment.")
        else:
            d = _load(); d["trials"][user] = datetime.now().isoformat(timespec="seconds"); _save(d)
        try:
            set_plan(user, "premium", days)
        except Exception:
            return False, _tn("n_trial_fail", "Activation impossible pour le moment.")
    return True, _tn("n_trial_ok", "Essai Premium activé pour {days} jours.", days=days)


# ═══ Codes promo ═══
@_safe(None)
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


@_safe(True)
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
        try:
            from src.core.db import is_db_available  # type: ignore[import-not-found]
            if _use_db() and not is_db_available():
                return False, 0, _tn("n_promo_offline", "Service momentanément indisponible, réessayez dans un instant.")
        except Exception:
            pass
        return False, 0, _tn("n_promo_invalid", "Code promo invalide.")
    if p["expires"] and date.fromisoformat(p["expires"]) < date.today():
        return False, 0, _tn("n_promo_expired", "Ce code a expiré.")
    if p["max_uses"] and p["uses"] >= p["max_uses"]:
        return False, 0, _tn("n_promo_unavail", "Ce code n'est plus disponible.")
    if user and _already_used(p["code"], user):
        return False, 0, _tn("n_promo_used", "Vous avez déjà utilisé ce code.")
    return True, p["percent"], _tn("n_promo_ok", "Code appliqué : −{pct} %", pct=p["percent"])


def apply_discount(price: float, percent: int) -> float:
    return round(price * (100 - max(0, min(100, percent))) / 100, 2)


@_safe(False)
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
        from src.core.db import is_db_available  # type: ignore[import-not-found]
        if not is_db_available():
            raise ConnectionError("Base indisponible : réessayez dans quelques secondes.")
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


# ═══ Administration : liste / suppression des codes, liste des essais ═══
@_safe([])
def list_promos() -> list:
    """Liste des codes promo (dicts : code, percent, max_uses, uses, expires)."""
    if _use_db():
        from src.core.db import db_cursor  # type: ignore[import-not-found]
        _ensure_schema()
        with db_cursor() as cur:
            cur.execute("SELECT code, percent, max_uses, uses, expires FROM promo_codes ORDER BY code")
            rows = cur.fetchall()
        return [{"code": r[0], "percent": int(r[1]), "max_uses": int(r[2] or 0), "uses": int(r[3] or 0),
                 "expires": r[4].isoformat() if r[4] else ""} for r in rows]
    return [dict(v, code=k) for k, v in sorted(_load()["promos"].items())]


@_safe(False)
def delete_promo(code: str) -> bool:
    code = _norm(code)
    if _use_db():
        from src.core.db import db_cursor  # type: ignore[import-not-found]
        _ensure_schema()
        with db_cursor() as cur:
            cur.execute("DELETE FROM promo_codes WHERE code = %s", (code,))
            return cur.rowcount > 0
    d = _load()
    ok = d["promos"].pop(code, None) is not None
    if ok:
        _save(d)
    return ok


@_safe([])
def list_trials() -> list:
    """Essais démarrés : [{user, started}] (le plus récent d'abord)."""
    if _use_db():
        from src.core.db import db_cursor  # type: ignore[import-not-found]
        _ensure_schema()
        with db_cursor() as cur:
            cur.execute("SELECT username, started_at FROM trials ORDER BY started_at DESC")
            return [{"user": r[0], "started": r[1].strftime("%d/%m/%Y %H:%M") if r[1] else ""} for r in cur.fetchall()]
    items = [{"user": u, "started": v} for u, v in _load()["trials"].items()]
    return sorted(items, key=lambda x: x["started"], reverse=True)


# ═══ Rappels d'expiration (notification dans l'app + email) ═══
@_safe(False)
def _mark_once(user: str, key: str) -> bool:
    """True si ce rappel n'avait jamais été envoyé (et le mémorise)."""
    with _LOCK:
        if _use_db():
            from src.core.db import db_cursor  # type: ignore[import-not-found]
            _ensure_schema()
            with db_cursor() as cur:
                cur.execute("INSERT INTO reminders (username, rkey) VALUES (%s, %s) ON CONFLICT DO NOTHING", (user, key))
                return cur.rowcount > 0
        d = _load()
        tag = f"{user}|{key}"
        if tag in d.setdefault("reminders", []):
            return False
        d["reminders"].append(tag)
        _save(d)
        return True


def _trial_started(user: str):
    for t in list_trials():
        if t["user"] == user:
            try:
                fmt = "%d/%m/%Y %H:%M" if "/" in t["started"] else None
                return datetime.strptime(t["started"], fmt) if fmt else datetime.fromisoformat(t["started"])
            except Exception:
                return None
    return None


def reminder_stage(info: dict, now=None):
    """Étape de rappel à envoyer pour ce compte : ("d3"|"expired"|None, date_expiration_iso, jours_restants)."""
    now = now or datetime.now()
    plan, exp = (info or {}).get("plan", "free"), (info or {}).get("premium_expires")
    if plan == "free" or not exp:
        return None, "", 0
    try:
        e = datetime.fromisoformat(exp)
    except Exception:
        return None, "", 0
    left = (e - now).total_seconds() / 86400
    if 0 < left <= 3:
        return "d3", exp[:10], max(1, int(left + 0.999))
    if -7 <= left <= 0:
        return "expired", exp[:10], 0
    return None, "", 0


def _reminder_text(stage: str, days_left: int, is_trial: bool) -> str:
    what = "essai Premium" if is_trial else "abonnement"
    if stage == "d3":
        return f"Votre {what} se termine dans {days_left} jour(s). Renouvelez depuis la page Premium pour garder vos outils."
    return f"Votre {what} a pris fin. Retrouvez toutes les fonctions en reprenant une formule depuis la page Premium."


def send_expiry_email(email: str, name: str, text: str) -> bool:
    """Email de rappel (réutilise la configuration SMTP de email_manager). Échec silencieux."""
    try:
        import smtplib
        from email.mime.multipart import MIMEMultipart
        from email.mime.text import MIMEText
        from src import email_manager as em  # type: ignore[import-not-found]
        if not em.SMTP_PASS or not email or "@" not in email:
            return False
        html = (f'<div style="font-family:Arial,sans-serif;max-width:560px;margin:auto;border:1px solid #e3e8f0;border-radius:16px;overflow:hidden">'
                f'<div style="background:linear-gradient(135deg,{em.NAVY},{em.BLUE});color:#fff;padding:22px 28px;font-size:22px;font-weight:800">✍️ {em.BRAND}</div>'
                f'<div style="padding:26px 28px;color:#33415c;font-size:15px;line-height:1.6">Bonjour {name},<br><br>{text}'
                f'<br><br><a href="https://videoscribe-ia.streamlit.app/?page=premium" style="display:inline-block;background:{em.BLUE};color:#fff;'
                f'padding:12px 22px;border-radius:10px;text-decoration:none;font-weight:700">Voir les formules</a></div>'
                f'<div style="background:{em.NAVY};color:{em.GOLD};text-align:center;padding:14px;font-size:12px">© Mbtech-services</div></div>')
        msg = MIMEMultipart("alternative")
        msg["Subject"] = f"⏳ Votre formule — {em.BRAND}"
        msg["From"] = f"{em.SENDER_NAME} <{em.SMTP_USER}>"
        msg["To"] = email
        msg.attach(MIMEText(f"Bonjour {name}, {text}", "plain", "utf-8"))
        msg.attach(MIMEText(html, "html", "utf-8"))
        with smtplib.SMTP(em.SMTP_HOST, em.SMTP_PORT, timeout=15) as srv:
            srv.ehlo(); srv.starttls(); srv.ehlo(); srv.login(em.SMTP_USER, em.SMTP_PASS)
            srv.sendmail(em.SMTP_USER, [email], msg.as_string())
        return True
    except Exception:
        return False


def run_reminders(user: str, info: dict) -> str:
    """À appeler une fois par session (voir app.py). Renvoie l'étape envoyée ("d3", "expired") ou "".
    `info` = list_users()[user] (plan, premium_expires, email). Chaque rappel n'est envoyé qu'UNE fois par échéance."""
    try:
        stage, exp_day, left = reminder_stage(info)
        if not stage:
            return ""
        if not _mark_once(user, f"{stage}:{exp_day}"):
            return ""
        started = _trial_started(user)
        exp = datetime.fromisoformat(info["premium_expires"])
        is_trial = bool(started and (exp - started).days <= 8 and info.get("plan") == "premium")
        text = _reminder_text(stage, left, is_trial)
        from src.notification_manager import notify  # type: ignore[import-not-found]
        notify(user, "card", text)
        send_expiry_email(info.get("email", ""), user, text)
        return stage
    except Exception:
        return ""


# ═══ Administration : durées d'abonnement (à vie, personnalisé, date précise) ═══
LIFETIME_DAYS = 36500   # 100 ans
DURATIONS = {"7 jours": 7, "30 jours": 30, "90 jours": 90, "1 an": 365, "À vie": LIFETIME_DAYS}


def plan_days(choice: str, custom_days: int = 0, until=None, now=None) -> int:
    """Convertit le choix de l'admin en nombre de jours. choice : clé de DURATIONS, "Personnalisé" ou "Jusqu'à une date"."""
    now = now or datetime.now()
    if choice in DURATIONS:
        return DURATIONS[choice]
    if choice == "Jusqu'à une date" and until:
        end = datetime(until.year, until.month, until.day, 23, 59)
        return max(1, (end - now).days + 1)
    return max(1, int(custom_days or 1))


def is_lifetime(expires_iso) -> bool:
    try:
        return datetime.fromisoformat(str(expires_iso)).year >= datetime.now().year + 90
    except Exception:
        return False


@_safe(None)
def reset_reminders(user: str) -> None:
    """Efface les rappels déjà envoyés pour ce compte (utile pour rejouer un test)."""
    with _LOCK:
        if _use_db():
            from src.core.db import db_cursor  # type: ignore[import-not-found]
            _ensure_schema()
            with db_cursor() as cur:
                cur.execute("DELETE FROM reminders WHERE username = %s", (user,))
            return
        d = _load()
        d["reminders"] = [t for t in d.get("reminders", []) if not t.startswith(f"{user}|")]
        _save(d)