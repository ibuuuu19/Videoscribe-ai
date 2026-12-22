"""
Communauté+ : série de jours / niveaux / badges, sujets suivis (« Pour toi »), réactions, meilleure réponse, remerciements,
groupes d'étude avec défi hebdomadaire, et outils d'étude sur un résumé (flashcards, question à l'IA, remix).

Stockage : src.docstore — collections « gami », « follows », « groups », « ai_quota » (+ champs ajoutés aux « posts »).

    from src import community_plus as cp
    cp.record(user, "analyse")        # à appeler après chaque analyse réussie (app / studio) pour la série et l'XP
"""

import uuid
from datetime import date, datetime, timedelta

from src import docstore  # type: ignore[import-not-found]
from src import social as so  # type: ignore[import-not-found]

# ───────────────────────── 1. Série, XP, niveaux, badges ─────────────────────────
XP = {"analyse": 10, "share": 15, "comment": 3, "review": 1, "like_recv": 2, "thanks_recv": 5,
      "best_answer": 20, "remix": 10, "challenge": 8, "react_recv": 1, "group": 10}
LEVELS = [0, 40, 120, 300, 600, 1000, 1600, 2500]          # seuil d'XP de chaque niveau (niveau 1 = 0 XP)
REACTIONS = ("useful", "clear", "review")

# badge : (id, trait SVG, couleur, compteur/condition)
BADGES = [
    ("first_share", "<path d='M12 3v12M7 8l5-5 5 5M5 21h14'/>", "#3B82F6", ("share", 1)),
    ("sharer10", "<path d='M12 3v12M7 8l5-5 5 5M5 21h14'/>", "#2563EB", ("share", 10)),
    ("liked10", "<path d='M20.8 4.6a5.5 5.5 0 0 0-7.8 0L12 5.7l-1-1.1a5.5 5.5 0 0 0-7.8 7.8l1 1.1L12 21l7.8-7.5 1-1.1a5.5 5.5 0 0 0 0-7.8z'/>", "#EC4899", ("like_recv", 10)),
    ("helper", "<path d='M5 12l5 5 9-10'/>", "#10B981", ("best_answer", 1)),
    ("thanked10", "<path d='M12 21s-8-5-8-11a4 4 0 0 1 8-1 4 4 0 0 1 8 1c0 6-8 11-8 11z'/>", "#F43F5E", ("thanks_recv", 10)),
    ("streak7", "<path d='M12 2c1 4 5 5 5 10a5 5 0 0 1-10 0c0-2 1-3 2-4 0 2 1 3 2 3 0-4-1-6 1-9z'/>", "#F59E0B", ("streak", 7)),
    ("streak30", "<path d='M12 2c1 4 5 5 5 10a5 5 0 0 1-10 0c0-2 1-3 2-4 0 2 1 3 2 3 0-4-1-6 1-9z'/>", "#EF4444", ("streak", 30)),
    ("reviser50", "<rect x='3' y='5' width='18' height='14' rx='2'/><path d='M7 10h10M7 14h6'/>", "#8B5CF6", ("review", 50)),
    ("analyst10", "<rect x='3' y='4' width='18' height='16' rx='3'/><path d='M10 9v6l5-3z'/>", "#14B8A6", ("analyse", 10)),
    ("social5", "<circle cx='9' cy='8' r='3'/><path d='M3 20c0-3 3-5 6-5s6 2 6 5M17 11a3 3 0 1 0 0-6M21 20c0-2-1.5-3.5-4-4'/>", "#0EA5E9", ("friends", 5)),
    ("founder", "<path d='M3 21V9l9-6 9 6v12M9 21v-6h6v6'/>", "#A855F7", ("group", 1)),
    ("challenger", "<path d='M8 21h8M12 17v4M7 4h10v5a5 5 0 0 1-10 0zM17 5h3v2a3 3 0 0 1-3 3M7 5H4v2a3 3 0 0 0 3 3'/>", "#D4AF37", ("challenge", 3)),
]
BADGE_IDS = [b[0] for b in BADGES]


def _today() -> date:
    return date.today()


def _g(user: str) -> dict:
    d = docstore.get("gami", user) or {}
    d.setdefault("days", []); d.setdefault("xp", 0); d.setdefault("c", {}); d.setdefault("badges", {}); d.setdefault("best", 0)
    return d


def streak_of(days: list) -> int:
    """Jours consécutifs d'activité, en comptant aujourd'hui ou, à défaut, hier (la série n'est pas perdue avant minuit)."""
    s = set(days)
    d = _today()
    if d.isoformat() not in s:
        d -= timedelta(days=1)
    n = 0
    while d.isoformat() in s:
        n += 1
        d -= timedelta(days=1)
    return n


def _stat(user: str, g: dict, key: str) -> int:
    if key == "streak":
        return max(streak_of(g["days"]), g.get("best", 0))
    if key == "friends":
        return len(so.friends_of(user))
    return int(g["c"].get(key, 0))


def record(user: str, kind: str, n: int = 1) -> list:
    """Enregistre une activité (série + XP + badges). Renvoie les badges nouvellement débloqués."""
    if not user or user == "guest":
        return []
    try:
        g = _g(user)
        t = _today().isoformat()
        if t not in g["days"]:
            g["days"].append(t)
            g["days"] = g["days"][-400:]
        g["c"][kind] = int(g["c"].get(kind, 0)) + n
        g["xp"] += XP.get(kind, 0) * n
        g["best"] = max(g.get("best", 0), streak_of(g["days"]))
        new = []
        for bid, _p, _c, (stat, need) in BADGES:
            if bid not in g["badges"] and _stat(user, g, stat) >= need:
                g["badges"][bid] = t
                new.append(bid)
        docstore.put("gami", user, g)
        for bid in new:
            so._notify(user, "award", f"Nouveau badge débloqué : {bid.replace('_', ' ')}")
        return new
    except Exception:
        return []


def level_of(xp: int) -> tuple:
    """(niveau, xp dans le niveau, xp nécessaire pour le suivant ; 0 si niveau max)."""
    lv = 1
    for i, th in enumerate(LEVELS):
        if xp >= th:
            lv = i + 1
    if lv >= len(LEVELS):
        return lv, xp - LEVELS[-1], 0
    return lv, xp - LEVELS[lv - 1], LEVELS[lv] - LEVELS[lv - 1]


def profile_gami(user: str) -> dict:
    g = _g(user)
    lv, cur, need = level_of(g["xp"])
    return {"xp": g["xp"], "level": lv, "cur": cur, "need": need, "streak": streak_of(g["days"]),
            "best": max(g.get("best", 0), streak_of(g["days"])), "active_today": _today().isoformat() in g["days"],
            "badges": g["badges"], "counts": g["c"]}


def level_of_user(user: str) -> int:
    return level_of(int((docstore.get("gami", user) or {}).get("xp", 0)))[0]


# ───────────────────────── 3. Sujets suivis, « Pour toi », tendances ─────────────────────────
TAG_FOLLOW_LIMIT = {0: 3, 1: 8, 2: 20, 3: 30}


def followed_tags(user: str) -> list:
    return list((docstore.get("follows", user) or {}).get("tags", []))


def follow_tag(user: str, tag: str, tier: int = 0) -> tuple[bool, str]:
    t = so.clean_tag(tag)
    tags = followed_tags(user)
    if not t:
        return False, "empty"
    if t in tags:
        return True, "ok"
    if len(tags) >= TAG_FOLLOW_LIMIT.get(tier, 3):
        return False, "limit"
    tags.append(t)
    docstore.put("follows", user, {"tags": tags})
    return True, "ok"


def unfollow_tag(user: str, tag: str) -> None:
    docstore.put("follows", user, {"tags": [t for t in followed_tags(user) if t != so.clean_tag(tag)]})


def trending(n: int = 8, days: int = 14) -> list:
    """[(tag, nb de posts)] sur les `days` derniers jours (repli : tout l'historique)."""
    since = (datetime.now() - timedelta(days=days)).isoformat()
    cnt: dict = {}
    allc: dict = {}
    for p in so._posts().values():
        if p.get("hidden") or p.get("group"):
            continue
        for t in so.post_tags(p):
            allc[t] = allc.get(t, 0) + 1
            if p["created"] >= since:
                cnt[t] = cnt.get(t, 0) + 1
    src = cnt or allc
    return sorted(src.items(), key=lambda kv: (-kv[1], kv[0]))[:n]


def for_you(user: str, limit: int = 40) -> list:
    """Posts des sujets suivis et des amis, triés par pertinence puis fraîcheur (hors groupes, hors mes posts)."""
    tags = set(followed_tags(user))
    friends = set(so.friends_of(user))
    out = []
    for p in so._posts().values():
        if p.get("hidden") or p.get("group") or p["author"] == user:
            continue
        m = len(tags & set(so.post_tags(p)))
        f = p["author"] in friends
        if not (m or f):
            continue
        out.append((m * 3 + (2 if f else 0) + len(p["likes"]) * .2, p["created"], p))
    out.sort(key=lambda x: (x[0], x[1]), reverse=True)
    return [p for *_, p in out[:limit]]


def notify_tag_followers(post: dict) -> None:
    """Prévient (max 30) les membres qui suivent l'un des tags du nouveau post."""
    tags = set(so.post_tags(post))
    if not tags:
        return
    n = 0
    for u, d in docstore.all_docs("follows").items():
        if u == post["author"] or not (tags & set(d.get("tags", []))):
            continue
        so._notify(u, "bell", f"Nouveau résumé sur #{sorted(tags & set(d['tags']))[0]} : « {post['title'][:40]} »")
        n += 1
        if n >= 30:
            break


# ───────────────────────── 5. Réactions, meilleure réponse, merci ─────────────────────────
def reacts(p: dict) -> dict:
    r = p.get("reacts") or {}
    return {k: list(r.get(k, [])) for k in REACTIONS}


def react(user: str, post_id: str, kind: str) -> bool:
    """Active/retire une réaction (une de chaque type par personne). Renvoie True si active."""
    if kind not in REACTIONS:
        return False
    p = docstore.get("posts", post_id)
    if not p:
        return False
    r = p.setdefault("reacts", {})
    lst = r.setdefault(kind, [])
    if user in lst:
        lst.remove(user)
        on = False
    else:
        lst.append(user)
        on = True
    docstore.put("posts", post_id, p)
    if on and p["author"] != user:
        record(p["author"], "react_recv")
    return on


def mark_best(user: str, post_id: str, comment_id: str) -> bool:
    """L'auteur du post désigne la meilleure réponse (re-cliquer la retire)."""
    p = docstore.get("posts", post_id)
    if not p or p["author"] != user:
        return False
    cm = next((c for c in p["comments"] if c["id"] == comment_id), None)
    if not cm:
        return False
    if p.get("best") == comment_id:
        p["best"] = ""
        docstore.put("posts", post_id, p)
        return False
    p["best"] = comment_id
    docstore.put("posts", post_id, p)
    if cm["user"] != user:
        record(cm["user"], "best_answer")
        so._notify(cm["user"], "check", f"{user} a choisi ta réponse comme meilleure réponse sur « {p['title'][:40]} »")
    return True


def thank(user: str, post_id: str, comment_id: str) -> bool:
    """Remercie l'auteur d'un commentaire (bascule). Impossible de se remercier soi-même."""
    p = docstore.get("posts", post_id)
    if not p:
        return False
    for c in p["comments"]:
        if c["id"] == comment_id:
            if c["user"] == user:
                return False
            t = c.setdefault("thanks", [])
            if user in t:
                t.remove(user)
                on = False
            else:
                t.append(user)
                on = True
            docstore.put("posts", post_id, p)
            if on:
                record(c["user"], "thanks_recv")
                so._notify(c["user"], "star", f"{user} t'a remercié pour ton commentaire")
            return on
    return False


def thanks_received(user: str) -> int:
    return sum(len(c.get("thanks", [])) for p in so._posts().values() for c in p["comments"] if c["user"] == user)


# ───────────────────────── 4. Outils d'étude sur un résumé ─────────────────────────
AI_QUESTIONS_PER_DAY = 8
_FC_SYS = ("Tu crées des flashcards d'étude à partir de notes de cours. Réponds UNIQUEMENT en JSON : "
           '{"cards":[{"q":"question courte et précise","a":"réponse claire en 1 à 3 phrases"}]}. '
           "Langue : @LANG@. Une idée par carte, pas de doublons, uniquement des faits présents dans les notes, rien d'inventé.")


def _notes_text(p: dict, limit: int = 8000) -> str:
    return "\n".join(f"- {n}" for n in p.get("notes", []))[:limit]


def cards_from_post(user: str, tier: int, p: dict, lang: str = "français") -> tuple[bool, str]:
    """Crée un paquet de flashcards (révision espacée) à partir d'un résumé de la communauté."""
    from src import flashcards as fc  # type: ignore[import-not-found]
    n = min(fc.CARD_LIMIT.get(tier, 0), 20)
    if n <= 0:
        return False, "locked"
    from src.ui.llm_tools import ask_json  # type: ignore[import-not-found]
    d = ask_json(_FC_SYS.replace("@LANG@", lang), f"Crée {n} flashcards à partir de ces notes :\n{_notes_text(p)}", quality=False)
    cards = [c for c in (d or {}).get("cards", []) if isinstance(c, dict) and c.get("q") and c.get("a")]
    if len(cards) < 3:
        return False, "fail"
    fc.save_deck(user, f"post:{p['id']}", p.get("title", ""), cards, tier)
    record(user, "review", 0)          # compte comme activité du jour (série)
    return True, str(len(cards))


def _ai_used(user: str) -> int:
    d = docstore.get("ai_quota", user) or {}
    return int(d.get("n", 0)) if d.get("day") == _today().isoformat() else 0


def ai_left(user: str) -> int:
    return max(0, AI_QUESTIONS_PER_DAY - _ai_used(user))


def ask_post(user: str, tier: int, p: dict, question: str, lang: str = "français") -> tuple[bool, str]:
    """Question libre à l'IA sur un résumé (Premium+). Renvoie (ok, réponse | code d'erreur)."""
    if tier < 3:
        return False, "locked"
    question = (question or "").strip()[:400]
    if len(question) < 3:
        return False, "empty"
    if ai_left(user) <= 0:
        return False, "limit"
    from src.ui.llm_tools import ask_text  # type: ignore[import-not-found]
    sys_p = (f"Tu es un assistant d'étude. Réponds en {lang}, de façon claire et concise, UNIQUEMENT à partir des notes ci-dessous. "
             "Si la réponse n'y figure pas, dis-le simplement.\n\nNOTES :\n" + _notes_text(p))
    out = ask_text(sys_p, [{"role": "user", "content": question}], quality=False, max_tokens=500)
    if not out:
        return False, "fail"
    docstore.put("ai_quota", user, {"day": _today().isoformat(), "n": _ai_used(user) + 1})
    return True, str(out).strip()


# ───────────────────────── 6. Groupes d'étude + défi hebdomadaire ─────────────────────────
GROUP_CREATE = {0: 0, 1: 1, 2: 3, 3: 10}
GROUP_JOIN = {0: 2, 1: 5, 2: 15, 3: 50}
CHALLENGE_Q = 5


def _groups() -> dict:
    return docstore.all_docs("groups")


def get_group(gid: str):
    return docstore.get("groups", gid)


def my_groups(user: str) -> list:
    return sorted([g for g in _groups().values() if user in g["members"]], key=lambda g: g["name"].lower())


def discover_groups(user: str, query: str = "") -> list:
    q = (query or "").strip().lower()
    res = [g for g in _groups().values() if user not in g["members"] and (not q or q in (g["name"] + " " + g.get("desc", "")).lower())]
    return sorted(res, key=lambda g: -len(g["members"]))[:30]


def created_count(user: str) -> int:
    return sum(1 for g in _groups().values() if g["owner"] == user)


def create_group(user: str, tier: int, name: str, desc: str = "") -> tuple[bool, str]:
    name = " ".join((name or "").split())[:40]
    if len(name) < 3:
        return False, "name"
    if GROUP_CREATE.get(tier, 0) <= created_count(user):
        return False, "limit_create"
    if len(my_groups(user)) >= GROUP_JOIN.get(tier, 2):
        return False, "limit_join"
    if any(g["name"].lower() == name.lower() for g in _groups().values()):
        return False, "exists"
    gid = uuid.uuid4().hex[:8]
    docstore.put("groups", gid, {"id": gid, "name": name, "desc": " ".join((desc or "").split())[:160], "owner": user,
                                 "members": [user], "created": so._now(), "challenge": {}})
    record(user, "group")
    return True, gid


def join_group(user: str, tier: int, gid: str) -> tuple[bool, str]:
    g = get_group(gid)
    if not g:
        return False, "gone"
    if user in g["members"]:
        return True, "ok"
    if len(my_groups(user)) >= GROUP_JOIN.get(tier, 2):
        return False, "limit_join"
    g["members"].append(user)
    docstore.put("groups", gid, g)
    so._notify(g["owner"], "users", f"{user} a rejoint ton groupe « {g['name']} »")
    return True, "ok"


def leave_group(user: str, gid: str) -> bool:
    g = get_group(gid)
    if not g or user not in g["members"] or g["owner"] == user:
        return False
    g["members"].remove(user)
    docstore.put("groups", gid, g)
    return True


def delete_group(user: str, gid: str, admin: bool = False) -> bool:
    g = get_group(gid)
    if not g or (g["owner"] != user and not admin):
        return False
    for p in list(so._posts().values()):
        if p.get("group") == gid:
            docstore.delete("posts", p["id"])
    docstore.delete("groups", gid)
    return True


def group_posts(gid: str) -> list:
    ps = [p for p in so._posts().values() if p.get("group") == gid and not p.get("hidden")]
    return sorted(ps, key=lambda p: p["created"], reverse=True)


def _week() -> str:
    y, w, _ = _today().isocalendar()
    return f"{y}-W{w:02d}"


_QZ_SYS = ("Tu crées un quiz QCM à partir de notes d'étude. Réponds UNIQUEMENT en JSON : "
           '{"questions":[{"q":"question","options":["A","B","C","D"],"answer":0,"explain":"une phrase"}]}. '
           "Langue : @LANG@. 4 options plausibles, une seule correcte (index 0 à 3), uniquement des faits présents dans les notes.")


def challenge_of(gid: str) -> dict:
    g = get_group(gid) or {}
    ch = g.get("challenge") or {}
    return ch if ch.get("week") == _week() else {}


def generate_challenge(user: str, gid: str, lang: str = "français") -> tuple[bool, str]:
    """Crée le quiz de la semaine à partir des résumés récents du groupe (un seul par semaine et par groupe)."""
    g = get_group(gid)
    if not g or user not in g["members"]:
        return False, "gone"
    if challenge_of(gid):
        return True, "exists"
    recent = group_posts(gid)[:6]
    if len(recent) < 2:
        return False, "few_posts"
    notes = "\n".join(f"[{p['title']}]\n" + _notes_text(p, 1800) for p in recent)[:9000]
    from src.ui.llm_tools import ask_json  # type: ignore[import-not-found]
    d = ask_json(_QZ_SYS.replace("@LANG@", lang), f"Crée {CHALLENGE_Q} questions à partir de ces notes :\n{notes}", quality=False)
    qs = []
    for q in (d or {}).get("questions", []):
        try:
            opts = [str(o) for o in q["options"]][:4]
            ans = int(q["answer"])
            if q.get("q") and len(opts) == 4 and 0 <= ans < 4:
                qs.append({"q": str(q["q"]), "options": opts, "answer": ans, "explain": str(q.get("explain", ""))})
        except Exception:
            continue
    if len(qs) < 3:
        return False, "fail"
    g["challenge"] = {"week": _week(), "questions": qs[:CHALLENGE_Q], "scores": {}, "by": user}
    docstore.put("groups", gid, g)
    return True, "ok"


def submit_challenge(user: str, gid: str, answers: list) -> tuple[bool, int, int]:
    g = get_group(gid)
    ch = challenge_of(gid)
    if not g or not ch or user not in g["members"] or user in ch["scores"]:
        return False, 0, 0
    qs = ch["questions"]
    score = sum(1 for q, a in zip(qs, answers) if a == q["answer"])
    ch["scores"][user] = {"score": score, "total": len(qs), "ts": so._now()}
    g["challenge"] = ch
    docstore.put("groups", gid, g)
    record(user, "challenge")
    return True, score, len(qs)


def leaderboard(gid: str) -> list:
    ch = challenge_of(gid)
    rows = [(u, s["score"], s["total"]) for u, s in (ch.get("scores") or {}).items()]
    return sorted(rows, key=lambda r: (-r[1], r[0]))