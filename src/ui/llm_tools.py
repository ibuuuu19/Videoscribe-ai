"""Petits utilitaires LLM (Groq) partagés par le pack publication et l'examen blanc."""

import json
import re
import time
from typing import Any


def notes_text(result: dict, limit: int = 9000) -> str:
    notes = result.get("notes") or []
    if isinstance(notes, str):
        notes = [notes]
    txt = "\n".join(f"- {n}" for n in notes if n)
    kw = result.get("keywords") or []
    if kw:
        txt += "\nMots-clés : " + ", ".join(str(k if not isinstance(k, (list, tuple)) else k[0]) for k in kw[:20])
    return txt[:limit]


def ask_json(system: str, user: str, quality: bool = True, max_tokens: int = 3500):
    """Appelle Groq et renvoie l'objet JSON de la réponse (ou None si échec)."""
    try:
        from groq import Groq  # type: ignore[import-not-found]
        from src.summarizer_llm import _get_groq_key, GROQ_MODELS  # type: ignore[import-not-found]
        client = Groq(api_key=_get_groq_key())
    except Exception:
        return None
    model = GROQ_MODELS["qualite" if quality else "rapide"]
    create: Any = client.chat.completions.create
    kw: dict = dict(model=model, temperature=0.3, max_tokens=max_tokens,
                    messages=[{"role": "system", "content": system}, {"role": "user", "content": user}])
    for attempt in range(3):
        try:
            try:
                resp = create(**kw, reasoning_effort="low")
            except Exception as e:
                if "reasoning" in str(e).lower() or "unexpected keyword" in str(e).lower():
                    resp = create(**kw)
                else:
                    raise
            raw = (resp.choices[0].message.content or "").strip()
            m = re.search(r"\{.*\}", raw, re.S)
            if m:
                return json.loads(m.group(0))
        except Exception as e:
            msg = str(e).lower()
            if any(k in msg for k in ("429", "rate", "timeout", "503", "overloaded", "connection")):
                time.sleep(1.5 * (attempt + 1))   # limite de débit / réseau : on patiente puis on réessaie
            continue
    return None


def ask_text(system: str, messages: list, quality: bool = False, max_tokens: int = 900):
    """Réponse texte libre (chat) : `messages` = [{"role": "user"|"assistant", "content": …}]. None si échec."""
    try:
        from groq import Groq  # type: ignore[import-not-found]
        from src.summarizer_llm import _get_groq_key, GROQ_MODELS  # type: ignore[import-not-found]
        client = Groq(api_key=_get_groq_key())
    except Exception:
        return None
    model = GROQ_MODELS["qualite" if quality else "rapide"]
    create: Any = client.chat.completions.create
    kw: dict = dict(model=model, temperature=0.2, max_tokens=max_tokens,
                    messages=[{"role": "system", "content": system}] + list(messages))
    for attempt in range(3):
        try:
            try:
                resp = create(**kw, reasoning_effort="low")
            except Exception as e:
                if "reasoning" in str(e).lower() or "unexpected keyword" in str(e).lower():
                    resp = create(**kw)
                else:
                    raise
            txt = (resp.choices[0].message.content or "").strip()
            txt = re.sub(r"<think>.*?</think>", "", txt, flags=re.S).strip()
            if txt:
                return txt
        except Exception as e:
            if any(k in str(e).lower() for k in ("429", "rate", "timeout", "503", "overloaded", "connection")):
                time.sleep(1.5 * (attempt + 1))
            continue
    return None