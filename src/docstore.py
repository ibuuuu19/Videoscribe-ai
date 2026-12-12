"""
Mini magasin de documents (collection, id → dict) : PostgreSQL (table app_docs, JSONB) si DATABASE_URL, sinon data/docs.json.
Utilisé par flashcards.py et social.py.

    from src.docstore import put, get, all_docs, delete
"""

import json
import os
import threading
from pathlib import Path

_LOCK = threading.Lock()
_FILE = Path("data") / "docs.json"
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
        cur.execute("""CREATE TABLE IF NOT EXISTS app_docs (
            coll TEXT NOT NULL, id TEXT NOT NULL, doc JSONB NOT NULL, updated_at TIMESTAMP DEFAULT NOW(),
            PRIMARY KEY (coll, id))""")
    _SCHEMA_OK = True


def _load() -> dict:
    try:
        return json.loads(_FILE.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _save(d: dict) -> None:
    _FILE.parent.mkdir(parents=True, exist_ok=True)
    tmp = _FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
    tmp.replace(_FILE)


def put(coll: str, id_: str, doc: dict) -> None:
    if _use_db():
        _ensure_schema()
        from src.core.db import db_cursor  # type: ignore[import-not-found]
        with db_cursor() as cur:
            cur.execute("""INSERT INTO app_docs (coll, id, doc) VALUES (%s,%s,%s::jsonb)
                ON CONFLICT (coll, id) DO UPDATE SET doc = EXCLUDED.doc, updated_at = NOW()""",
                        (coll, id_, json.dumps(doc, ensure_ascii=False)))
        return
    with _LOCK:
        d = _load()
        d.setdefault(coll, {})[id_] = doc
        _save(d)


def get(coll: str, id_: str):
    if _use_db():
        _ensure_schema()
        from src.core.db import db_cursor, read_retry  # type: ignore[import-not-found]

        def _q():
            with db_cursor() as cur:
                cur.execute("SELECT doc FROM app_docs WHERE coll=%s AND id=%s", (coll, id_))
                return cur.fetchone()
        r = read_retry(_q)
        if not r:
            return None
        return r[0] if isinstance(r[0], dict) else json.loads(r[0])
    return _load().get(coll, {}).get(id_)


def all_docs(coll: str) -> dict:
    """{id: doc} de toute la collection."""
    if _use_db():
        _ensure_schema()
        from src.core.db import db_cursor, read_retry  # type: ignore[import-not-found]

        def _q():
            with db_cursor() as cur:
                cur.execute("SELECT id, doc FROM app_docs WHERE coll=%s", (coll,))
                return cur.fetchall()
        return {i: (d if isinstance(d, dict) else json.loads(d)) for i, d in read_retry(_q)}
    return dict(_load().get(coll, {}))


def delete(coll: str, id_: str) -> None:
    if _use_db():
        _ensure_schema()
        from src.core.db import db_cursor  # type: ignore[import-not-found]
        with db_cursor() as cur:
            cur.execute("DELETE FROM app_docs WHERE coll=%s AND id=%s", (coll, id_))
        return
    with _LOCK:
        d = _load()
        d.get(coll, {}).pop(id_, None)
        _save(d)