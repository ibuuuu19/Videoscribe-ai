"""
Préférences de notification (par utilisateur) : bannière, son, titre de l'onglet, catégories, heures calmes.

Catégories : reminder (rappels), social (amis, j'aime, commentaires), referral (parrainage, récompenses), system (tout le reste).
Stockage : src.docstore, collection « notif_prefs ».

    from src.notif_prefs import get_prefs, set_prefs, category_of, should_alert
"""

import re
from datetime import datetime

from src import docstore  # type: ignore[import-not-found]

CATS = ("reminder", "social", "referral", "system")
TONES = ("pop", "chime", "soft")
DEFAULTS = {
    "banner": True, "sound": True, "title": True, "browser": False, "tone": "pop", "volume": 60,
    "cats": {c: True for c in CATS},
    "quiet": {"on": False, "start": "22:00", "end": "07:00"},
}


def get_prefs(user: str) -> dict:
    d = docstore.get("notif_prefs", user) or {}
    p = {**DEFAULTS, **{k: v for k, v in d.items() if k in DEFAULTS}}
    p["cats"] = {**DEFAULTS["cats"], **(d.get("cats") or {})}
    p["quiet"] = {**DEFAULTS["quiet"], **(d.get("quiet") or {})}
    if p["tone"] not in TONES:
        p["tone"] = "pop"
    p["volume"] = max(0, min(100, int(p["volume"])))
    return p


def set_prefs(user: str, prefs: dict) -> None:
    docstore.put("notif_prefs", user, prefs)


_RE_REF = re.compile(r"filleul|parrain|palier|jours gratuits|récompense", re.I)
_RE_SOC = re.compile(r"ami|aimé|commenté|demande d'ami|communauté", re.I)
_RE_REM = re.compile(r"rappel|reminder|série|streak|objectif|à revoir|flashcard", re.I)


def category_of(notif: dict) -> str:
    text = str(notif.get("text", ""))
    icon = str(notif.get("icon", ""))
    if _RE_REF.search(text):
        return "referral"
    if _RE_SOC.search(text):
        return "social"
    if _RE_REM.search(text) or icon == "clock":
        return "reminder"
    return "system"


def _mins(hhmm: str) -> int:
    try:
        h, m = hhmm.split(":")
        return int(h) * 60 + int(m)
    except Exception:
        return 0


def in_quiet(prefs: dict, now: datetime | None = None) -> bool:
    q = prefs["quiet"]
    if not q.get("on"):
        return False
    now = now or datetime.now()
    cur, a, b = now.hour * 60 + now.minute, _mins(q["start"]), _mins(q["end"])
    return (a <= cur < b) if a <= b else (cur >= a or cur < b)


def should_alert(prefs: dict, notif: dict, now: datetime | None = None) -> bool:
    """Bannière / son autorisés pour cette notification ? (la notification reste toujours dans la liste)"""
    return bool(prefs["cats"].get(category_of(notif), True)) and not in_quiet(prefs, now)