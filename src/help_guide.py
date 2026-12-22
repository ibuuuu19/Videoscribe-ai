"""
Guide de l'application — DYNAMIQUE.

  • Les chiffres (cartes, partages, dossiers, examens, parrainage, analyses/jour) sont lus dans le code : ils ne deviennent jamais faux.
  • Chaque fonctionnalité déclare sa section avec @section(...) : une nouvelle fonctionnalité = une petite fonction ici (ou dans son propre module).
  • L'administrateur peut ajouter / remplacer / masquer des sections depuis l'onglet « Aide » de l'admin, sans redéployer (stockage docstore).
  • Les questions sans réponse sont enregistrées (docstore « help_gaps ») pour savoir quoi documenter ensuite.

    from src.help_guide import get_guide, sections_text, search, log_gap
"""

import hashlib
import re
from datetime import datetime

_REG: dict = {}          # key -> {"title","page","kw","fn"}


def section(key: str, title: str, page: str = "", kw: str = ""):
    """Décorateur : enregistre la section `key`. La fonction renvoie le texte (str) et peut lire les constantes du code."""
    def deco(fn):
        _REG[key] = {"title": title, "page": page, "kw": kw, "fn": fn}
        return fn
    return deco


def _try(fn, default=None):
    try:
        return fn()
    except Exception:
        return default


# ───────────── sections (les nombres viennent du code) ─────────────
@section("analyse", "Analyse", "analyse", "analyse résumé youtube lien vidéo notes mots-clés langue traduction export")
def _analyse():
    lim = _try(lambda: __import__("src.core.config", fromlist=["FREE_DAILY_LIMIT"]).FREE_DAILY_LIMIT)
    quota = (f"Le plan Gratuit permet {lim} analyses par jour (le compteur est en haut de l'écran) ; "
             if lim else "Le plan Gratuit a un nombre d'analyses par jour limité (compteur en haut de l'écran) ; ")
    return ("Page principale. On colle un lien YouTube, l'IA récupère la transcription et produit un résumé en notes numérotées, des mots-clés et des questions. "
            "Le résultat s'affiche en onglets (Résumé, Studio, Export…). " + quota +
            "les formules payantes sont illimitées. Chaque analyse est enregistrée automatiquement dans l'Historique.")


@section("historique", "Historique", "historique", "historique dossiers tags retrouver supprimer déplacer anciennes analyses")
def _historique():
    fl = _try(lambda: __import__("src.pages.history", fromlist=["_FOLDER_LIMIT"])._FOLDER_LIMIT, {1: 3, 2: 10})
    return (f"Retrouve toutes tes analyses passées : ouvrir, supprimer, ranger dans des dossiers (menu ⋮ → Déplacer vers…). "
            f"Dossiers : {fl.get(1, 3)} en Basique, {fl.get(2, 10)} en Premium, illimités en Premium+. Le nombre d'analyses conservées dépend de la formule.")


@section("stats", "Statistiques", "stats", "statistiques stats série streak objectif hebdomadaire score parrainage filleuls")
def _stats():
    return ("Suivi personnel : série de jours d'étude (streak), objectif de la semaine (modifiable avec le curseur), score moyen aux examens blancs, graphique des 14 derniers jours. "
            "Plus bas : le bloc Parrainage avec ton nombre de filleuls inscrits et actifs, ton niveau et ton lien à partager.")


@section("revision", "Révision (flashcards)", "revision", "révision flashcards cartes paquets à revoir afficher la réponse difficile bien facile espacée")
def _revision():
    cl = _try(lambda: __import__("src.flashcards", fromlist=["CARD_LIMIT"]).CARD_LIMIT, {1: 10, 2: 25, 3: 60})
    return (f"Les flashcards se créent depuis une analyse : onglet Studio → « Flashcards & révision espacée » → Générer ({cl.get(1)} cartes par vidéo en Basique, {cl.get(2)} en Premium, {cl.get(3)} en Premium+). "
            "La page Révision regroupe les cartes à revoir aujourd'hui de tous tes paquets. Déroulé : on voit la question, on clique « Afficher la réponse », puis on se note : "
            "À revoir (la carte revient aujourd'hui), Difficile (revient bientôt), Bien (revient plus tard) ou Facile (revient bien plus tard). Plus on répond bien, plus les révisions s'espacent. "
            "« À revoir aujourd'hui » compte les cartes dues ; les cartes neuves sont dues tout de suite. Une session terminée compte dans la série d'étude.")


@section("communaute", "Communauté", "communaute", "communauté partager résumé amis fil likes commentaires signaler public ajouter ami")
def _communaute():
    so = _try(lambda: __import__("src.social", fromlist=["x"]))
    free = getattr(so, "SHARE_LIMIT_FREE", 3)
    rep = getattr(so, "REPORT_HIDE", 3)
    return ("Réseau intégré. Fil : résumés partagés par tous les membres, avec recherche, tags et tri (récents, populaires, mes amis) ; on peut aimer, commenter, enregistrer un résumé dans son historique ou signaler un contenu. "
            "Amis : chercher un pseudo, envoyer une demande, accepter ou refuser. Mes partages : tes résumés publiés (retirables à tout moment). "
            "Pour partager : ouvre une analyse puis clique « Partager avec la communauté ». Un résumé partagé est PUBLIC (visible par tous les inscrits). "
            f"Le plan Gratuit permet {free} partages, les formules payantes sont illimitées. Un contenu signalé par {rep} personnes est masqué en attendant la décision de l'administrateur. "
            + _cplus_help())


def _cplus_help() -> str:
    cp = _try(lambda: __import__("src.community_plus", fromlist=["x"]))
    if not cp:
        return ""
    t, c, j = cp.TAG_FOLLOW_LIMIT, cp.GROUP_CREATE, cp.GROUP_JOIN
    return ("Communauté+ : série de jours d'activité (analyser, réviser, partager, commenter), niveaux et badges gagnés grâce à l'XP. "
            f"Onglet « Pour toi » : suis des sujets (#tags) pour personnaliser ton fil — {t[0]} en Gratuit, {t[1]} en Basique, {t[2]} en Premium, {t[3]} en Premium+ — et vois les tendances. "
            "Sur chaque résumé : réagir (Utile / Clair / À réviser), remercier un commentaire, l'auteur peut choisir la meilleure réponse. "
            "Menu « Étudier » : créer des flashcards depuis un résumé (dès Basique), poser une question à l'IA (Premium+, "
            f"{cp.AI_QUESTIONS_PER_DAY} par jour), ou remixer le résumé avec tes notes. "
            f"Groupes d'étude (privés aux membres) : groupes rejoints {j[0]} en Gratuit, {j[1]} en Basique, {j[2]} en Premium, {j[3]} en Premium+ ; "
            f"groupes créés : {c[0]} / {c[1]} / {c[2]} / {c[3]} selon le plan. Chaque semaine, un défi de 5 questions généré à partir des résumés du groupe, avec classement. "
            "Pour partager dans un groupe : bouton de partage d'une analyse puis « Où partager ? ».")


@section("studio", "Studio (examen blanc, pack, chat, quiz)", "analyse", "studio examen blanc chronométré pack publication youtube chat vidéo quiz actions")
def _studio():
    mx = _try(lambda: __import__("src.ui.mock_exam", fromlist=["_limits"])._limits, lambda t: (5, 8) if t < 2 else (10, 15))
    (n1, m1), (n2, m2) = mx(1), mx(2)
    return (f"Dans l'onglet Studio d'une analyse : Quiz interactif (Premium) ; Examen blanc chronométré (dès Basique : {n1} questions en {m1} min en Basique, {n2} questions en {m2} min en Premium) ; "
            "Pack publication YouTube (Premium : description, chapitres, tags) ; Chat avec la vidéo (Premium+ : questions-réponses basées sur les notes, sources citées) ; Flashcards (dès Basique).")


@section("premium", "Premium et abonnements", "premium", "premium plans prix abonnement basique premium+ essai gratuit 7 jours code promo paiement annuler")
def _premium():
    return ("Quatre formules : Gratuit, Basique, Premium, Premium+. Chaque formule inclut celle d'avant. Un essai Premium de 7 jours existe, une seule fois par compte. "
            "Un code promo peut être saisi avant le paiement. Le paiement se fait en ligne ; l'abonnement se renouvelle automatiquement et s'annule à tout moment (au moins 24 h avant le renouvellement). "
            "La page Premium détaille toutes les fonctions de chaque formule.")


@section("parrainage", "Parrainage", "premium", "parrainage parrain filleul code lien invitation récompense jours gratuits bronze argent or platine")
def _parrainage():
    rf = _try(lambda: __import__("src.referral", fromlist=["x"]))
    days = getattr(rf, "BONUS_DAYS", 3)
    _tf = getattr(rf, "tiers", None)
    tiers = (_try(_tf, []) if callable(_tf) else []) or []
    pal = ", ".join(f"{t['name']} ({t['threshold']}, {'automatique' if t.get('auto') else 'validé par l’administrateur'})" for t in tiers)
    return (f"Chaque utilisateur a un code de parrainage et un lien (visibles dans Statistiques et Premium). Quand un ami s'inscrit avec ton code puis fait sa première analyse, il devient « actif » et tu gagnes {days} jours gratuits. "
            + (f"Des paliers se débloquent selon le nombre de filleuls actifs : {pal}." if pal else ""))


@section("compte", "Profil, paramètres, notifications", "config", "profil paramètres langue thème mode clair sombre notifications mot de passe compte avatar déconnexion")
def _compte():
    return ("Le menu de l'avatar (en haut à droite) donne accès au Profil, aux Paramètres (langue, couleur, thème), aux Notifications, au Contact et à la déconnexion, ainsi qu'au changement de thème clair/sombre. "
            "Les Notifications regroupent rappels, demandes d'amis, likes, commentaires et récompenses.")


@section("contact", "Contact et support", "contact", "contact support aide problème bug erreur question écrire message")
def _contact():
    return "En cas de problème que cet assistant ne résout pas : page Contact pour écrire à l'équipe."


# ───────────── guide fusionné (code + sections de l'admin) ─────────────
def custom_sections() -> dict:
    try:
        from src import docstore  # type: ignore[import-not-found]
        return docstore.all_docs("help_custom")
    except Exception:
        return {}


def auto_guide() -> dict:
    out = {}
    for k, v in _REG.items():
        txt = _try(v["fn"], "") or ""
        out[k] = {"title": v["title"], "page": v["page"], "kw": v["kw"], "text": txt}
    return out


def get_guide() -> dict:
    """Sections auto (nombres lus dans le code) + sections de l'admin (ajout, remplacement par même clé, ou masquage)."""
    g = auto_guide()
    for k, c in custom_sections().items():
        if c.get("hidden"):
            g.pop(k, None)
        elif c.get("text", "").strip():
            g[k] = {"title": c.get("title") or k, "page": c.get("page", ""), "kw": c.get("kw", ""), "text": c["text"].strip()}
    return g


def sections_text(guide: dict | None = None) -> str:
    g = guide or get_guide()
    return "\n\n".join(f"## {k} — {v['title']}\n{v['text']}" for k, v in g.items())


_STOP = set("les des une est pour que qui dans comment quoi quel quelle quels quelles fonctionne fonctionnent faire avec sur par pas mais aux the and how what does can you with for are this that une mon ton son ses mes tes ces cette cet ils elle elles nous vous peux peut puis plus très aussi sans ainsi donc car dont où ou et en au du de la le un à y se ne ni sa ta ma".split())


def search(question: str, n: int = 2, guide: dict | None = None) -> list:
    """Repli sans IA : clés des n sections les plus proches (mots-clés et titre comptent triple ; mots vides ignorés)."""
    g = guide or get_guide()
    tok = lambda t: set(re.findall(r"\w{3,}", t.lower())) - _STOP
    words = tok(question)
    scored = []
    for k, v in g.items():
        strong = tok(v["title"] + " " + v["kw"])
        body = tok(v["text"])
        scored.append((3 * len(words & strong) + len(words & body), k))
    scored.sort(reverse=True)
    return [k for s, k in scored[:n] if s > 0]


# ───────────── questions sans réponse ─────────────
def log_gap(question: str) -> None:
    try:
        from src import docstore  # type: ignore[import-not-found]
        q = question.strip()[:300]
        gid = hashlib.md5(q.lower().encode("utf-8")).hexdigest()[:10]
        d = docstore.get("help_gaps", gid) or {"q": q, "count": 0}
        d["count"] += 1
        d["last"] = datetime.now().isoformat(timespec="seconds")
        docstore.put("help_gaps", gid, d)
    except Exception:
        pass


def gaps() -> list:
    try:
        from src import docstore  # type: ignore[import-not-found]
        return sorted(docstore.all_docs("help_gaps").items(), key=lambda kv: (-kv[1]["count"], kv[1].get("last", "")))
    except Exception:
        return []


def clear_gap(gid: str) -> None:
    try:
        from src import docstore  # type: ignore[import-not-found]
        docstore.delete("help_gaps", gid)
    except Exception:
        pass