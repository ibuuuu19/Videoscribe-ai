"""
Suivi d'étude : journal d'activité (examens, chat, analyses), série de jours (streak), objectif hebdomadaire.

Stockage : PostgreSQL si DATABASE_URL est défini (tables créées automatiquement), sinon data/study.json.

    from src.study_log import log_study, streak, week_count, get_goal, set_goal, recent_scores, daily_counts
"""

import json
import os
import threading
from datetime import date, datetime, timedelta
from pathlib import Path

_LOCK = threading.Lock()
_FILE = Path("data") / "study.json"
_SCHEMA_OK = False
KINDS = ("exam", "chat", "analysis", "quiz")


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
        cur.execute("""CREATE TABLE IF NOT EXISTS study_log (
            id SERIAL PRIMARY KEY, username TEXT NOT NULL, day DATE NOT NULL DEFAULT CURRENT_DATE,
            kind TEXT NOT NULL, video_id TEXT, score INT, total INT, created_at TIMESTAMP DEFAULT NOW())""")
        cur.execute("CREATE INDEX IF NOT EXISTS study_log_user_day ON study_log (username, day)")
        cur.execute("CREATE TABLE IF NOT EXISTS study_goals (username TEXT PRIMARY KEY, per_week INT NOT NULL DEFAULT 5)")
    _SCHEMA_OK = True


def _load() -> dict:
    try:
        return json.loads(_FILE.read_text(encoding="utf-8"))
    except Exception:
        return {"log": [], "goals": {}}


def _save(d: dict) -> None:
    _FILE.parent.mkdir(exist_ok=True)
    _FILE.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")


def _today() -> date:
    return date.today()


def log_study(user: str, kind: str, video_id: str = "", score=None, total=None, day=None) -> bool:
    """Enregistre une activité d'étude. Silencieux en cas d'échec (ne doit jamais casser l'app)."""
    if not user or kind not in KINDS:
        return False
    day = day or _today()
    try:
        if _use_db():
            from src.core.db import db_cursor  # type: ignore[import-not-found]
            _ensure_schema()
            with db_cursor() as cur:
                cur.execute("INSERT INTO study_log (username, day, kind, video_id, score, total) VALUES (%s,%s,%s,%s,%s,%s)",
                            (user, day, kind, video_id or None, score, total))
            return True
        with _LOCK:
            d = _load()
            d["log"].append({"user": user, "day": day.isoformat(), "kind": kind, "video_id": video_id or "",
                             "score": score, "total": total, "ts": datetime.now().isoformat(timespec="seconds")})
            d["log"] = d["log"][-5000:]
            _save(d)
        return True
    except Exception:
        return False


def _rows(user: str, since: date) -> list:
    """[(day: date, kind, video_id, score, total)] depuis `since`, du plus ancien au plus récent."""
    try:
        if _use_db():
            from src.core.db import db_cursor  # type: ignore[import-not-found]
            _ensure_schema()
            with db_cursor() as cur:
                cur.execute("SELECT day, kind, video_id, score, total FROM study_log WHERE username=%s AND day>=%s ORDER BY id", (user, since))
                return [(r[0] if isinstance(r[0], date) else date.fromisoformat(str(r[0])[:10]), r[1], r[2] or "", r[3], r[4]) for r in cur.fetchall()]
        d = _load()
        out = []
        for r in d["log"]:
            if r.get("user") == user and r.get("day", "") >= since.isoformat():
                out.append((date.fromisoformat(r["day"]), r["kind"], r.get("video_id", ""), r.get("score"), r.get("total")))
        return out
    except Exception:
        return []


def daily_counts(user: str, days: int = 14) -> list:
    """[(date, nb_activités)] pour les `days` derniers jours (aujourd'hui inclus), jours vides = 0."""
    start = _today() - timedelta(days=days - 1)
    cnt: dict = {}
    for r in _rows(user, start):
        cnt[r[0]] = cnt.get(r[0], 0) + 1
    return [(start + timedelta(days=i), cnt.get(start + timedelta(days=i), 0)) for i in range(days)]


def streak(user: str) -> int:
    """Jours consécutifs avec activité, jusqu'à aujourd'hui (ou hier : la série n'est pas perdue avant la fin de la journée)."""
    days = {r[0] for r in _rows(user, _today() - timedelta(days=400))}
    cur = _today() if _today() in days else _today() - timedelta(days=1)
    n = 0
    while cur in days:
        n += 1
        cur -= timedelta(days=1)
    return n


def week_count(user: str) -> int:
    """Nombre de jours d'étude distincts depuis lundi."""
    monday = _today() - timedelta(days=_today().weekday())
    return len({r[0] for r in _rows(user, monday)})


def recent_scores(user: str, limit: int = 10) -> list:
    """[(date, pourcentage)] des derniers examens blancs, du plus ancien au plus récent."""
    out = [(r[0], round(100 * r[3] / r[4])) for r in _rows(user, _today() - timedelta(days=365))
           if r[1] == "exam" and r[3] is not None and r[4]]
    return out[-limit:]


def get_goal(user: str) -> int:
    try:
        if _use_db():
            from src.core.db import db_cursor  # type: ignore[import-not-found]
            _ensure_schema()
            with db_cursor() as cur:
                cur.execute("SELECT per_week FROM study_goals WHERE username=%s", (user,))
                r = cur.fetchone()
                return int(r[0]) if r else 5
        return int(_load()["goals"].get(user, 5))
    except Exception:
        return 5


def set_goal(user: str, per_week: int) -> bool:
    per_week = max(1, min(7, int(per_week)))
    try:
        if _use_db():
            from src.core.db import db_cursor  # type: ignore[import-not-found]
            _ensure_schema()
            with db_cursor() as cur:
                cur.execute("INSERT INTO study_goals (username, per_week) VALUES (%s,%s) "
                            "ON CONFLICT (username) DO UPDATE SET per_week=EXCLUDED.per_week", (user, per_week))
            return True
        with _LOCK:
            d = _load()
            d["goals"][user] = per_week
            _save(d)
        return True
    except Exception:
        return False