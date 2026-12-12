"""
Parrainage : registre des filleuls, compteurs (inscrits / actifs), jours gratuits, paliers de récompenses, codes personnalisés.

Règles
  • Un filleul n'a qu'un parrain ; pas d'auto-parrainage ; plafond MAX_PER_DAY inscriptions par parrain et par jour
    (au-delà : enregistré mais « signalé », exclu des compteurs jusqu'à vérification admin).
  • Un filleul est « actif » dès sa première analyse → +BONUS_DAYS jours gratuits crédités au parrain (une seule fois).
  • Les paliers se basent sur le nombre de filleuls ACTIFS. Paliers « auto » : accordés tout seuls ; sinon : bouton « Accorder » (admin).

Stockage : PostgreSQL si DATABASE_URL (tables créées automatiquement), sinon data/referral.json.

    from src.referral import register_referral, mark_active, counts, recent, tiers, progress
"""

import json
import os
import threading
from datetime import datetime, timedelta, date
from pathlib import Path

BONUS_DAYS = 3
BONUS_PLAN = "basique"     # plan donné si le parrain est en formule gratuite
MAX_PER_DAY = 20
LIFETIME_DAYS = 36500
_TIER_RANK = {"free": 0, "basique": 1, "premium": 2, "premium_plus": 3}

DEFAULT_TIERS = [
    {"key": "bronze", "name": "Bronze", "threshold": 5, "plan": "premium", "days": 15, "auto": True},
    {"key": "argent", "name": "Argent", "threshold": 15, "plan": "premium", "days": 30, "auto": True},
    {"key": "or", "name": "Or — Ambassadeur", "threshold": 50, "plan": "premium_plus", "days": 30, "auto": False},
    {"key": "platine", "name": "Platine", "threshold": 100, "plan": "premium_plus", "days": LIFETIME_DAYS, "auto": False},
]

_LOCK = threading.Lock()
_FILE = Path("data") / "referral.json"
_SCHEMA_OK = False


# ── accès aux autres modules (isolés pour les tests) ──
def _list_users() -> dict:
    from src.user_manager import list_users  # type: ignore[import-not-found]
    return list_users()


def _set_plan(user: str, plan: str, days: int) -> bool:
    from src.user_manager import set_plan  # type: ignore[import-not-found]
    return bool(set_plan(user, plan, days))


def _notify(user: str, icon: str, text: str) -> None:
    try:
        from src.notification_manager import notify  # type: ignore[import-not-found]
        notify(user, icon, text)
    except Exception:
        pass


def _own_code(user: str) -> str:
    from src.ui.storage import get_referral_code  # type: ignore[import-not-found]
    return get_referral_code(user)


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
        cur.execute("""CREATE TABLE IF NOT EXISTS referrals (
            referee TEXT PRIMARY KEY, referrer TEXT NOT NULL, code TEXT, created_at TIMESTAMP DEFAULT NOW(),
            active_at TIMESTAMP, flagged BOOLEAN DEFAULT FALSE, credited BOOLEAN DEFAULT FALSE)""")
        cur.execute("CREATE INDEX IF NOT EXISTS referrals_referrer ON referrals (referrer)")
        cur.execute("""CREATE TABLE IF NOT EXISTS referral_rewards (
            username TEXT, tier_key TEXT, granted_at TIMESTAMP DEFAULT NOW(), granted_by TEXT, PRIMARY KEY (username, tier_key))""")
        cur.execute("CREATE TABLE IF NOT EXISTS referral_config (k TEXT PRIMARY KEY, v TEXT)")
    _SCHEMA_OK = True


# ═══ stockage ═══
def _fload() -> dict:
    try:
        d = json.loads(_FILE.read_text(encoding="utf-8"))
    except Exception:
        d = {}
    d.setdefault("refs", {}); d.setdefault("rewards", {}); d.setdefault("config", {})
    return d


def _fsave(d: dict) -> None:
    _FILE.parent.mkdir(exist_ok=True)
    _FILE.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")


def _iso(v) -> str:
    return v.isoformat(timespec="seconds") if hasattr(v, "isoformat") else (str(v) if v else "")


def _all_refs() -> list:
    """[{referee, referrer, code, created_at, active_at, flagged, credited}] (dates ISO ou '')."""
    if _use_db():
        from src.core.db import db_cursor  # type: ignore[import-not-found]
        _ensure_schema()
        with db_cursor() as cur:
            cur.execute("SELECT referee, referrer, code, created_at, active_at, flagged, credited FROM referrals ORDER BY created_at")
            return [{"referee": r[0], "referrer": r[1], "code": r[2] or "", "created_at": _iso(r[3]), "active_at": _iso(r[4]),
                     "flagged": bool(r[5]), "credited": bool(r[6])} for r in cur.fetchall()]
    return list(_fload()["refs"].values())


def _get_ref(referee: str):
    for r in _all_refs():
        if r["referee"] == referee:
            return r
    return None


def _cfg_get(key: str, default=None):
    try:
        if _use_db():
            from src.core.db import db_cursor  # type: ignore[import-not-found]
            _ensure_schema()
            with db_cursor() as cur:
                cur.execute("SELECT v FROM referral_config WHERE k=%s", (key,))
                r = cur.fetchone()
                return json.loads(r[0]) if r else default
        return _fload()["config"].get(key, default)
    except Exception:
        return default


def _cfg_set(key: str, value) -> None:
    if _use_db():
        from src.core.db import db_cursor  # type: ignore[import-not-found]
        _ensure_schema()
        with db_cursor() as cur:
            cur.execute("INSERT INTO referral_config (k, v) VALUES (%s,%s) ON CONFLICT (k) DO UPDATE SET v=EXCLUDED.v",
                        (key, json.dumps(value, ensure_ascii=False)))
        return
    with _LOCK:
        d = _fload(); d["config"][key] = value; _fsave(d)


def _rewards_of(user: str = "") -> list:
    """[(username, tier_key, granted_at, by)]"""
    if _use_db():
        from src.core.db import db_cursor  # type: ignore[import-not-found]
        _ensure_schema()
        with db_cursor() as cur:
            if user:
                cur.execute("SELECT username, tier_key, granted_at, granted_by FROM referral_rewards WHERE username=%s", (user,))
            else:
                cur.execute("SELECT username, tier_key, granted_at, granted_by FROM referral_rewards")
            return [(r[0], r[1], _iso(r[2]), r[3] or "") for r in cur.fetchall()]
    out = []
    for k, v in _fload()["rewards"].items():
        u, t = k.split("|", 1)
        if not user or u == user:
            out.append((u, t, v.get("at", ""), v.get("by", "")))
    return out


def _add_reward(user: str, tier_key: str, by: str) -> bool:
    """False si déjà accordée (anti double récompense)."""
    if _use_db():
        from src.core.db import db_cursor  # type: ignore[import-not-found]
        _ensure_schema()
        with db_cursor() as cur:
            cur.execute("INSERT INTO referral_rewards (username, tier_key, granted_by) VALUES (%s,%s,%s) ON CONFLICT DO NOTHING", (user, tier_key, by))
            return cur.rowcount > 0
    with _LOCK:
        d = _fload(); k = f"{user}|{tier_key}"
        if k in d["rewards"]:
            return False
        d["rewards"][k] = {"at": datetime.now().isoformat(timespec="seconds"), "by": by}
        _fsave(d)
        return True


# ═══ codes ═══
def _norm(code: str) -> str:
    return "".join(str(code or "").split()).upper()[:30]


def list_aliases() -> dict:
    return dict(_cfg_get("aliases", {}) or {})


def set_alias(alias: str, username: str) -> tuple:
    a = _norm(alias)
    if len(a) < 4 or not a.replace("-", "").replace("_", "").isalnum():
        return False, "Alias invalide (4 caractères min., lettres/chiffres)."
    if username not in _list_users():
        return False, "Utilisateur introuvable."
    al = list_aliases()
    if a in al and al[a] != username:
        return False, "Alias déjà utilisé."
    al[a] = username
    _cfg_set("aliases", al)
    return True, a


def delete_alias(alias: str) -> None:
    al = list_aliases(); al.pop(_norm(alias), None); _cfg_set("aliases", al)


def codes_of(user: str) -> dict:
    """Codes d'un utilisateur : {'custom': [alias…], 'default': code généré}."""
    try:
        d = _own_code(user)
    except Exception:
        d = ""
    return {"custom": sorted(a for a, u in list_aliases().items() if u == user), "default": d}


def resolve_code(code: str) -> str:
    """Nom d'utilisateur du parrain pour un code (alias personnalisé ou code généré), sinon ''."""
    c = _norm(code)
    if not c:
        return ""
    al = list_aliases()
    if c in al:
        return al[c]
    for u in _list_users():
        try:
            if _own_code(u).upper() == c:
                return u
        except Exception:
            continue
    return ""


# ═══ inscription / activation ═══
def register_referral(code: str, new_user: str) -> tuple:
    """À appeler juste après la création du compte. Renvoie (ok, parrain_ou_raison)."""
    ref = resolve_code(code)
    if not ref:
        return False, "code_inconnu"
    if ref == new_user:
        return False, "auto_parrainage"
    if _get_ref(new_user):
        return False, "deja_parraine"
    today = date.today().isoformat()
    n_today = sum(1 for r in _all_refs() if r["referrer"] == ref and r["created_at"][:10] == today and not r["flagged"])
    flagged = n_today >= MAX_PER_DAY
    row = {"referee": new_user, "referrer": ref, "code": _norm(code), "created_at": datetime.now().isoformat(timespec="seconds"),
           "active_at": "", "flagged": flagged, "credited": False}
    if _use_db():
        from src.core.db import db_cursor  # type: ignore[import-not-found]
        _ensure_schema()
        with db_cursor() as cur:
            cur.execute("INSERT INTO referrals (referee, referrer, code, flagged) VALUES (%s,%s,%s,%s) ON CONFLICT DO NOTHING",
                        (new_user, ref, row["code"], flagged))
    else:
        with _LOCK:
            d = _fload(); d["refs"][new_user] = row; _fsave(d)
    if not flagged:
        _notify(ref, "users", f"Nouveau filleul : **{new_user}**. Vous gagnez +{BONUS_DAYS} jours dès sa première analyse.")
    return True, ref


def _plan_info(user: str) -> tuple:
    info = (_list_users().get(user) or {})
    exp = info.get("premium_expires")
    try:
        exp_dt = datetime.fromisoformat(str(exp)) if exp else None
    except Exception:
        exp_dt = None
    plan = info.get("plan", "free") or "free"
    if exp_dt and exp_dt < datetime.now():
        plan = "free"
    return plan, exp_dt, info.get("role", "")


def grant_days(user: str, plan: str, days: int) -> bool:
    """Ajoute des jours sans jamais rétrograder : plan actuel ≥ plan offert → on prolonge ; sinon on passe au plan offert."""
    cur_plan, exp, role = _plan_info(user)
    if role == "admin":
        return False
    if exp and exp.year >= datetime.now().year + 90:      # déjà à vie
        return False
    if _TIER_RANK.get(cur_plan, 0) >= _TIER_RANK.get(plan, 0) and cur_plan != "free" and exp:
        left = max(0, (exp - datetime.now()).days) + 1
        return _set_plan(user, cur_plan, left + days)
    return _set_plan(user, plan, days)


def mark_active(user: str) -> dict:
    """À appeler à chaque analyse enregistrée : active le filleul, crédite le parrain, accorde les paliers « auto ». Idempotent."""
    r = _get_ref(user)
    if not r or r["active_at"] or r["flagged"]:
        return {}
    now = datetime.now().isoformat(timespec="seconds")
    if _use_db():
        from src.core.db import db_cursor  # type: ignore[import-not-found]
        _ensure_schema()
        with db_cursor() as cur:
            cur.execute("UPDATE referrals SET active_at=NOW(), credited=TRUE WHERE referee=%s AND active_at IS NULL", (user,))
            if cur.rowcount == 0:
                return {}
    else:
        with _LOCK:
            d = _fload(); row = d["refs"].get(user)
            if not row or row["active_at"]:
                return {}
            row["active_at"] = now; row["credited"] = True; _fsave(d)
    ref = r["referrer"]
    grant_days(ref, BONUS_PLAN, BONUS_DAYS)
    _notify(ref, "users", f"Votre filleul **{user}** est actif → +{BONUS_DAYS} jours gratuits.")
    return {"referrer": ref, "rewards": check_rewards(ref)}


# ═══ compteurs ═══
def counts(user: str) -> dict:
    rows = [r for r in _all_refs() if r["referrer"] == user and not r["flagged"]]
    act = sum(1 for r in rows if r["active_at"])
    return {"signups": len(rows), "active": act, "pending": len(rows) - act, "days": act * BONUS_DAYS}


def recent(user: str, n: int = 8) -> list:
    """[(nom_masqué, date_inscription, actif)] du plus récent au plus ancien."""
    rows = [r for r in _all_refs() if r["referrer"] == user and not r["flagged"]]
    rows.sort(key=lambda r: r["created_at"], reverse=True)
    return [(_mask(r["referee"]), r["created_at"][:10], bool(r["active_at"])) for r in rows[:n]]


def _mask(name: str) -> str:
    return (name[:2] + "***") if len(name) > 2 else name[:1] + "***"


# ═══ paliers ═══
def tiers() -> list:
    t = _cfg_get("tiers") or DEFAULT_TIERS
    return sorted(t, key=lambda x: x["threshold"])


def set_tiers(new: list) -> None:
    _cfg_set("tiers", sorted(new, key=lambda x: x["threshold"]))


def progress(active: int) -> dict:
    """{'current': palier atteint ou None, 'next': prochain palier ou None, 'left': filleuls restants}"""
    ts = tiers()
    cur = None
    for t in ts:
        if active >= t["threshold"]:
            cur = t
    nxt = next((t for t in ts if active < t["threshold"]), None)
    return {"current": cur, "next": nxt, "left": (nxt["threshold"] - active) if nxt else 0}


def granted(user: str) -> set:
    return {t for _, t, _, _ in _rewards_of(user)}


def grant_reward(user: str, tier_key: str, by: str = "auto") -> bool:
    t = next((x for x in tiers() if x["key"] == tier_key), None)
    if not t or not _add_reward(user, tier_key, by):
        return False
    grant_days(user, t["plan"], int(t["days"]))
    _notify(user, "award", f"Palier **{t['name']}** atteint — récompense activée. Merci pour votre soutien !")
    return True


def check_rewards(user: str) -> list:
    """Accorde les paliers « auto » atteints et pas encore reçus ; renvoie leurs noms."""
    act = counts(user)["active"]
    got = []
    for t in tiers():
        if t.get("auto") and act >= t["threshold"] and t["key"] not in granted(user):
            if grant_reward(user, t["key"], "auto"):
                got.append(t["name"])
    return got


def pending_rewards() -> list:
    """[(username, tier)] paliers manuels atteints non accordés."""
    ts = [t for t in tiers() if not t.get("auto")]
    if not ts:
        return []
    by: dict = {}
    for r in _all_refs():
        if not r["flagged"] and r["active_at"]:
            by[r["referrer"]] = by.get(r["referrer"], 0) + 1
    done = {(u, t) for u, t, _, _ in _rewards_of()}
    out = []
    for u, n in by.items():
        for t in ts:
            if n >= t["threshold"] and (u, t["key"]) not in done:
                out.append((u, t))
    return sorted(out, key=lambda x: (-x[1]["threshold"], x[0]))


def leaderboard(limit: int = 50) -> list:
    """[{user, signups, active, tier}] trié par filleuls actifs."""
    agg: dict = {}
    for r in _all_refs():
        if r["flagged"]:
            continue
        a = agg.setdefault(r["referrer"], {"signups": 0, "active": 0})
        a["signups"] += 1
        a["active"] += 1 if r["active_at"] else 0
    rows = []
    for u, a in agg.items():
        cur = progress(a["active"])["current"]
        rows.append({"user": u, "signups": a["signups"], "active": a["active"], "tier": cur["name"] if cur else "—"})
    return sorted(rows, key=lambda x: (-x["active"], -x["signups"]))[:limit]


def flagged() -> list:
    return [r for r in _all_refs() if r["flagged"]]


def unflag(referee: str) -> bool:
    if _use_db():
        from src.core.db import db_cursor  # type: ignore[import-not-found]
        _ensure_schema()
        with db_cursor() as cur:
            cur.execute("UPDATE referrals SET flagged=FALSE WHERE referee=%s", (referee,))
            return cur.rowcount > 0
    with _LOCK:
        d = _fload()
        if referee in d["refs"]:
            d["refs"][referee]["flagged"] = False; _fsave(d); return True
    return False