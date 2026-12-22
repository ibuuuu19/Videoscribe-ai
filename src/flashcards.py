"""
Flashcards + révision espacée (algorithme type SM-2 simplifié).

Un paquet = un utilisateur + une vidéo. Chaque carte a : q, a, ease, interval (jours), due (date ISO), reps.
Notes : 0 = À revoir, 1 = Difficile, 2 = Bien, 3 = Facile.

    from src.flashcards import save_deck, get_deck, due_cards, review, list_decks, deck_stats, CARD_LIMIT
"""

import hashlib
from datetime import date, timedelta

from src import docstore  # type: ignore[import-not-found]

COLL = "flashcards"
CARD_LIMIT = {0: 0, 1: 10, 2: 25, 3: 60}      # cartes par vidéo selon le plan (0 = verrouillé)


def _id(user: str, video_id: str) -> str:
    return f"{user}::{video_id}"


def _today() -> date:
    return date.today()


def _new_card(q: str, a: str) -> dict:
    cid = hashlib.md5((q + "|" + a).encode("utf-8")).hexdigest()[:8]
    return {"id": cid, "q": q.strip(), "a": a.strip(), "ease": 2.5, "interval": 0, "due": _today().isoformat(), "reps": 0}


def save_deck(user: str, video_id: str, title: str, cards: list, tier: int) -> dict:
    """Crée/fusionne un paquet. `cards` = [{q,a}]. Les cartes déjà connues gardent leur progression."""
    limit = CARD_LIMIT.get(tier, 0) or 0
    old = get_deck(user, video_id) or {}
    known = {c["id"]: c for c in old.get("cards", [])}
    out = []
    for c in cards:
        q, a = str(c.get("q", "")).strip(), str(c.get("a", "")).strip()
        if len(q) < 3 or len(a) < 1:
            continue
        nc = _new_card(q, a)
        out.append(known.get(nc["id"], nc))
        if limit and len(out) >= limit:
            break
    deck = {"user": user, "video_id": video_id, "title": title, "cards": out}
    docstore.put(COLL, _id(user, video_id), deck)
    return deck


def get_deck(user: str, video_id: str):
    return docstore.get(COLL, _id(user, video_id))


def delete_deck(user: str, video_id: str) -> None:
    docstore.delete(COLL, _id(user, video_id))


def list_decks(user: str) -> list:
    return [d for d in docstore.all_docs(COLL).values() if d.get("user") == user]


def is_due(card: dict, today=None) -> bool:
    return card.get("due", "") <= (today or _today()).isoformat()


def due_cards(user: str, video_id: str | None = None) -> list:
    """[(video_id, title, card)] des cartes à revoir aujourd'hui (tous les paquets, ou un seul)."""
    res = []
    for d in list_decks(user):
        if video_id and d["video_id"] != video_id:
            continue
        for c in d["cards"]:
            if is_due(c):
                res.append((d["video_id"], d.get("title", ""), c))
    res.sort(key=lambda t: (t[2].get("due", ""), t[2].get("reps", 0)))
    return res


def schedule(card: dict, grade: int, today=None) -> dict:
    """Applique la note (0-3) et renvoie la carte mise à jour (nouvelle échéance)."""
    today = today or _today()
    c = dict(card)
    ease = float(c.get("ease", 2.5))
    reps = int(c.get("reps", 0))
    interval = int(c.get("interval", 0))
    if grade <= 0:
        reps, interval, ease = 0, 0, max(1.3, ease - 0.2)       # à revoir : de nouveau aujourd'hui
    else:
        if reps == 0:
            interval = {1: 1, 2: 1, 3: 3}[grade]
        elif reps == 1:
            interval = {1: 2, 2: 3, 3: 6}[grade]
        else:
            mult = {1: 1.2, 2: ease, 3: ease * 1.3}[grade]
            interval = max(interval + 1, round(interval * mult))
        reps += 1
        ease = max(1.3, ease + {1: -0.15, 2: 0.0, 3: 0.15}[grade])
    c.update(ease=round(ease, 2), reps=reps, interval=interval,
             due=(today + timedelta(days=interval)).isoformat())
    return c


def review(user: str, video_id: str, card_id: str, grade: int) -> bool:
    d = get_deck(user, video_id)
    if not d:
        return False
    for i, c in enumerate(d["cards"]):
        if c["id"] == card_id:
            d["cards"][i] = schedule(c, grade)
            docstore.put(COLL, _id(user, video_id), d)
            try:   # série de jours + XP de la Communauté
                from src import community_plus as _cp  # type: ignore[import-not-found]
                _cp.record(user, "review")
            except Exception:
                pass
            return True
    return False


def deck_stats(deck: dict) -> dict:
    cards = deck.get("cards", [])
    return {"total": len(cards), "due": sum(1 for c in cards if is_due(c)),
            "learned": sum(1 for c in cards if c.get("interval", 0) >= 7)}


def total_due(user: str) -> int:
    return sum(deck_stats(d)["due"] for d in list_decks(user))