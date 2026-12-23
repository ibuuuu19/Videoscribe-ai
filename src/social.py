"""
Réseau social intégré : partage public de résumés, amis, likes, commentaires, signalements.

Règles
  • Un résumé partagé est PUBLIC (visible par tous les inscrits). L'auteur peut le retirer à tout moment.
  • Plan Gratuit : SHARE_LIMIT_FREE partages actifs max ; autres plans : illimité.
  • Commentaires : 500 caractères, COMMENTS_PER_DAY par jour et par personne.
  • Signalement : à REPORT_HIDE signalements distincts, le partage est masqué automatiquement (l'admin décide ensuite).
  • Amis : demande → acceptation (ou refus) ; on peut retirer un ami.

Stockage : src.docstore (collections « posts » et « friends »).

    from src.social import share_post, feed, toggle_like, add_comment, friends_of, send_request, ...
"""

import re
import uuid
from datetime import datetime

from src import docstore  # type: ignore[import-not-found]

SHARE_LIMIT_FREE = 3
COMMENTS_PER_DAY = 30
REPORT_HIDE = 3
MAX_COMMENT = 500
MAX_NOTES = 40


_TUPLE = re.compile(r"""^\(\s*['"](.+?)['"]\s*,\s*[-\d.eE]+\s*\)$""")


def clean_tag(t) -> str:
    """Un mot-clé propre. KeyBERT renvoie des couples (mot, score) : on garde le mot ; gère aussi leur forme texte « ('mot', 0.39) »."""
    if isinstance(t, (tuple, list)) and t:
        t = t[0]
    t = str(t).strip()
    m = _TUPLE.match(t)
    if m:
        t = m.group(1)
    return t.strip().lower().lstrip("#")[:24]


def post_tags(p: dict) -> list:
    out = []
    for t in p.get("tags", []):
        c = clean_tag(t)
        if c and c not in out:
            out.append(c)
    return out


def _now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def _list_users() -> dict:
    from src.user_manager import list_users  # type: ignore[import-not-found]
    return list_users()


def _cp(fn: str, *a, **k):
    """Appelle community_plus (série, XP, badges…) sans jamais faire échouer l'action principale."""
    try:
        from src import community_plus as cp  # type: ignore[import-not-found]
        return getattr(cp, fn)(*a, **k)
    except Exception:
        return None


def _notify(user: str, icon: str, text: str) -> None:
    try:
        from src.notification_manager import notify  # type: ignore[import-not-found]
        notify(user, icon, text)
    except Exception as e:  # ne bloque jamais l'action, mais laisse une trace dans les logs
        import logging
        logging.getLogger("videoscribe.social").warning("notification non envoyée à %s : %s", user, e)


# ───────────────────────── Partages ─────────────────────────
def _posts() -> dict:
    return docstore.all_docs("posts")


def my_posts(user: str) -> list:
    ps = [p for p in _posts().values() if p["author"] == user]
    return sorted(ps, key=lambda p: p["created"], reverse=True)


def is_shared(user: str, video_id: str, group: str = "") -> bool:
    return any(p["video_id"] == video_id and p.get("group", "") == group for p in my_posts(user))


def can_share(user: str, tier: int) -> bool:
    return tier >= 1 or len(my_posts(user)) < SHARE_LIMIT_FREE


def share_post(user: str, tier: int, record: dict, tags=None, group: str = "", extra: dict | None = None) -> tuple[bool, str]:
    """Partage un résumé (public, ou dans un groupe d'étude si `group`). Renvoie (ok, code) ; code ∈ ok | already | limit | empty | nogroup."""
    notes = [str(n) for n in (record.get("notes") or [])][:MAX_NOTES]
    if not notes:
        return False, "empty"
    if group:
        g = docstore.get("groups", group)
        if not g or user not in g.get("members", []):
            return False, "nogroup"
    if is_shared(user, record.get("video_id", ""), group):
        return False, "already"
    if not can_share(user, tier):
        return False, "limit"
    clean = []
    for t in (tags or list(record.get("keywords") or [])[:5]):
        t = clean_tag(t)
        if t and t not in clean:
            clean.append(t)
    pid = uuid.uuid4().hex[:10]
    doc = {
        "id": pid, "author": user, "video_id": record.get("video_id", ""), "title": str(record.get("title", ""))[:140],
        "lang": record.get("lang", ""), "notes": notes, "tags": clean[:6], "created": _now(),
        "likes": [], "comments": [], "reports": [], "hidden": False,
    }
    if group:
        doc["group"] = group
    if extra:
        doc.update(extra)
    docstore.put("posts", pid, doc)
    _cp("record", user, "share")
    if not group:
        _cp("notify_tag_followers", doc)
    else:
        g = docstore.get("groups", group) or {}
        for m in g.get("members", [])[:40]:
            if m != user:
                _notify(m, "users", f"{user} a partagé « {doc['title'][:40]} » dans {g.get('name', 'ton groupe')}")
    return True, "ok"


def remix_post(user: str, tier: int, post_id: str, added: str) -> tuple[bool, str]:
    """Republie le résumé d'un autre membre avec TES notes en plus ; l'original est cité (remix_of)."""
    p = docstore.get("posts", post_id)
    added = " ".join((added or "").split())[:300]
    if not p or p.get("hidden") or p["author"] == user:
        return False, "gone"
    if len(added) < 3:
        return False, "empty"
    if p.get("group"):
        g = docstore.get("groups", p["group"]) or {}
        if user not in g.get("members", []):
            return False, "nogroup"
    rec = {"video_id": f"{p['video_id']}~remix~{user}", "title": p["title"], "lang": p.get("lang", ""),
           "notes": list(p["notes"])[:MAX_NOTES - 1] + ["✎ " + added]}
    ok, code = share_post(user, tier, rec, tags=post_tags(p), group=p.get("group", ""),
                          extra={"remix_of": post_id, "remix_author": p["author"], "own_notes": [added]})
    if ok:
        _cp("record", user, "remix")
        _notify(p["author"], "star", f"{user} a remixé ton résumé « {p['title'][:40]} »")
    return ok, code


def unshare(user: str, post_id: str, admin: bool = False) -> bool:
    p = docstore.get("posts", post_id)
    if not p or (p["author"] != user and not admin):
        return False
    docstore.delete("posts", post_id)
    return True


def get_post(post_id: str):
    return docstore.get("posts", post_id)


def feed(query: str = "", tag: str = "", sort: str = "recent", authors=None, limit: int = 50) -> list:
    """Fil public (hors masqués). sort : recent | popular. authors : restreint à ces auteurs (fil des amis)."""
    q = (query or "").strip().lower()
    tag = (tag or "").strip().lower().lstrip("#")
    res = []
    for p in _posts().values():
        if p.get("hidden") or p.get("group"):
            continue
        if authors is not None and p["author"] not in authors:
            continue
        ptags = post_tags(p)
        if tag and tag not in ptags:
            continue
        if q and q not in (p["title"] + " " + " ".join(ptags) + " " + p["author"]).lower():
            continue
        res.append(p)
    if sort == "popular":
        res.sort(key=lambda p: (len(p["likes"]) * 2 + len(p["comments"]), p["created"]), reverse=True)
    else:
        res.sort(key=lambda p: p["created"], reverse=True)
    return res[:limit]


def top_tags(n: int = 12) -> list:
    cnt: dict = {}
    for p in _posts().values():
        if not p.get("hidden") and not p.get("group"):
            for t in post_tags(p):
                cnt[t] = cnt.get(t, 0) + 1
    return [t for t, _ in sorted(cnt.items(), key=lambda kv: -kv[1])[:n]]


def add_view(user: str, post_id: str) -> None:
    """Compte une vue unique par utilisateur (hors auteur)."""
    p = docstore.get("posts", post_id)
    if not p or not user or p.get("author") == user:
        return
    v = p.setdefault("viewers", [])
    if user in v:
        return
    v.append(user)
    if len(v) > 5000:
        del v[:len(v) - 5000]
    p["views"] = int(p.get("views", 0)) + 1
    docstore.put("posts", post_id, p)


def view_count(p: dict) -> int:
    return int(p.get("views", 0) or 0)


def toggle_like(user: str, post_id: str) -> bool:
    """Renvoie True si le like est maintenant actif."""
    p = docstore.get("posts", post_id)
    if not p:
        return False
    if user in p["likes"]:
        p["likes"].remove(user)
        on = False
    else:
        p["likes"].append(user)
        on = True
        if p["author"] != user:
            _notify(p["author"], "star", f"{user} a aimé ton résumé « {p['title'][:40]} »")
            _cp("record", p["author"], "like_recv")
    docstore.put("posts", post_id, p)
    return on


def comments_today(user: str) -> int:
    day = datetime.now().date().isoformat()
    return sum(1 for p in _posts().values() for c in p["comments"] if c["user"] == user and c["ts"].startswith(day))


def add_comment(user: str, post_id: str, text: str, parent: str = "") -> tuple[bool, str]:
    """Ajoute un commentaire. `parent` : id du commentaire auquel on répond (les réponses restent à un seul niveau)."""
    text = (text or "").strip()[:MAX_COMMENT]
    if len(text) < 2:
        return False, "empty"
    p = docstore.get("posts", post_id)
    if not p or p.get("hidden"):
        return False, "gone"
    if comments_today(user) >= COMMENTS_PER_DAY:
        return False, "limit"
    cm = {"id": uuid.uuid4().hex[:8], "user": user, "text": text, "ts": _now()}
    target = None
    if parent:
        target = next((c for c in p["comments"] if c["id"] == parent), None)
        if not target:
            return False, "gone"
        cm["parent"] = target.get("parent") or target["id"]      # on rattache toujours au commentaire racine
        cm["to"] = target["user"]
    p["comments"].append(cm)
    docstore.put("posts", post_id, p)
    if target and target["user"] != user:
        _notify(target["user"], "mail", f"{user} a répondu à ton commentaire sur « {p['title'][:40]} »")
    if p["author"] != user and not (target and target["user"] == p["author"]):
        _notify(p["author"], "mail", f"{user} a commenté « {p['title'][:40]} »")
    _cp("record", user, "comment")
    return True, "ok"


def like_comment(user: str, post_id: str, comment_id: str) -> bool:
    """Aime / n'aime plus un commentaire. Renvoie True s'il est aimé après l'appel."""
    p = docstore.get("posts", post_id)
    if not p or p.get("hidden"):
        return False
    for c in p["comments"]:
        if c["id"] == comment_id:
            likes = c.setdefault("likes", [])
            if user in likes:
                likes.remove(user)
                docstore.put("posts", post_id, p)
                return False
            likes.append(user)
            docstore.put("posts", post_id, p)
            if c["user"] != user:
                _notify(c["user"], "star", f"{user} a aimé ton commentaire")
                _cp("record", c["user"], "like_recv")
            return True
    return False


def delete_comment(user: str, post_id: str, comment_id: str, admin: bool = False) -> bool:
    p = docstore.get("posts", post_id)
    if not p:
        return False
    for c in p["comments"]:
        if c["id"] == comment_id and (c["user"] == user or p["author"] == user or admin):
            # supprime aussi les réponses rattachées
            p["comments"] = [x for x in p["comments"] if x["id"] != comment_id and x.get("parent") != comment_id]
            if p.get("best") == comment_id:
                p["best"] = ""
            docstore.put("posts", post_id, p)
            return True
    return False


def report(user: str, post_id: str) -> bool:
    p = docstore.get("posts", post_id)
    if not p or p["author"] == user:
        return False
    if user not in p["reports"]:
        p["reports"].append(user)
        if len(p["reports"]) >= REPORT_HIDE:
            p["hidden"] = True
        docstore.put("posts", post_id, p)
    return True


def reported_posts() -> list:
    return sorted([p for p in _posts().values() if p["reports"]], key=lambda p: -len(p["reports"]))


def restore(post_id: str) -> None:
    p = docstore.get("posts", post_id)
    if p:
        p.update(hidden=False, reports=[])
        docstore.put("posts", post_id, p)


# ───────────────────────── Amis ─────────────────────────
def _fr(user: str) -> dict:
    d = docstore.get("friends", user) or {}
    # dédoublonne (une demande envoyée deux fois n'apparaît qu'une fois)
    return {k: list(dict.fromkeys(d.get(k, []))) for k in ("friends", "incoming", "outgoing")}


def _put_fr(user: str, d: dict) -> None:
    docstore.put("friends", user, d)


def friends_of(user: str) -> list:
    return sorted(_fr(user)["friends"])


def requests_of(user: str) -> dict:
    d = _fr(user)
    return {"incoming": d["incoming"], "outgoing": d["outgoing"]}


def relation(user: str, other: str) -> str:
    """self | friend | incoming (il m'a invité) | outgoing (je l'ai invité) | none"""
    if user == other:
        return "self"
    d = _fr(user)
    if other in d["friends"]:
        return "friend"
    if other in d["incoming"]:
        return "incoming"
    if other in d["outgoing"]:
        return "outgoing"
    return "none"


def send_request(user: str, other: str) -> str:
    """Renvoie : sent | friends (demande croisée → amis) | self | unknown | exists."""
    if user == other:
        return "self"
    if other not in _list_users():
        return "unknown"
    rel = relation(user, other)
    if rel == "incoming":
        accept(user, other)
        return "friends"
    if rel in ("friend", "outgoing"):
        return "exists"
    a, b = _fr(user), _fr(other)
    if other not in a["outgoing"]:
        a["outgoing"].append(other)
    if user not in b["incoming"]:
        b["incoming"].append(user)
    _put_fr(user, a)
    _put_fr(other, b)
    _notify(other, "user", f"{user} t'a envoyé une demande d'ami")
    return "sent"


def accept(user: str, other: str) -> bool:
    a, b = _fr(user), _fr(other)
    if other not in a["incoming"]:
        return False
    a["incoming"].remove(other)
    if other in b["outgoing"]:
        b["outgoing"].remove(other)
    for x, y, d in ((user, other, a), (other, user, b)):
        if y not in d["friends"]:
            d["friends"].append(y)
        _put_fr(x, d)
    _notify(other, "check", f"{user} a accepté ta demande d'ami")
    _notify(user, "users", f"Tu es maintenant ami avec {other}")      # confirmation côté accepteur
    return True


def decline(user: str, other: str) -> None:
    """Refuse (ou annule une demande envoyée)."""
    a, b = _fr(user), _fr(other)
    for lst, name in ((a["incoming"], other), (a["outgoing"], other), (b["incoming"], user), (b["outgoing"], user)):
        if name in lst:
            lst.remove(name)
    _put_fr(user, a)
    _put_fr(other, b)


def remove_friend(user: str, other: str) -> None:
    a, b = _fr(user), _fr(other)
    if other in a["friends"]:
        a["friends"].remove(other)
    if user in b["friends"]:
        b["friends"].remove(user)
    _put_fr(user, a)
    _put_fr(other, b)


def search_users(user: str, q: str, limit: int = 8) -> list:
    q = (q or "").strip().lower()
    if len(q) < 2:
        return []
    return [u for u in sorted(_list_users()) if q in u.lower() and u != user][:limit]


def stats(user: str) -> dict:
    mine = my_posts(user)
    return {"posts": len(mine), "likes": sum(len(p["likes"]) for p in mine), "friends": len(friends_of(user))}


# ───────────── profil public ─────────────
BIO_MAX, LOC_MAX, WEB_MAX = 160, 40, 80


def get_profile(user: str) -> dict:
    d = docstore.get("profiles", user) or {}
    return {"bio": d.get("bio", ""), "location": d.get("location", ""), "website": d.get("website", "")}


def save_profile(user: str, bio: str = "", location: str = "", website: str = "") -> tuple[bool, str]:
    """Enregistre la description publique. Le site web doit commencer par http(s):// (sinon https:// est ajouté)."""
    bio = " ".join(str(bio or "").split())[:BIO_MAX]
    location = " ".join(str(location or "").split())[:LOC_MAX]
    website = str(website or "").strip()[:WEB_MAX]
    if website:
        if not re.match(r"^https?://", website, re.I):
            website = "https://" + website
        if not re.match(r"^https?://[^\s<>\"']+\.[^\s<>\"']+$", website, re.I):
            return False, "url"
    docstore.put("profiles", user, {"bio": bio, "location": location, "website": website})
    return True, ""


def posts_by(user: str) -> list:
    """Posts publics (non masqués) d'un membre, du plus récent au plus ancien."""
    res = [p for p in _posts().values() if p.get("author") == user and not p.get("hidden") and not p.get("group")]
    res.sort(key=lambda p: p["created"], reverse=True)
    return res


def member_since(user: str) -> str:
    """Date d'inscription (ISO, '' si inconnue)."""
    try:
        return str((_list_users().get(user) or {}).get("created_at", ""))[:10]
    except Exception:
        return ""


def profile_stats(user: str) -> dict:
    mine = posts_by(user)
    return {"posts": len(mine), "likes": sum(len(p["likes"]) for p in mine), "thanks": _cp("thanks_received", user) or 0,
            "views": sum(int(p.get("views", 0) or 0) for p in mine), "friends": len(friends_of(user))}