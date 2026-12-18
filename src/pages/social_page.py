"""
Communauté : fil de résumés partagés (style X/Twitter), amis, mes partages.
Page « communaute ».

    from src.pages.social_page import render_social, render_share_button, render_social_admin
    render_social(user, tier)                               # page entière
    render_share_button(record, tier, user)                 # bouton « Partager » (analyse / historique)
    render_social_admin()                                   # onglet admin : signalements
"""

import streamlit as st

from src import social as so  # type: ignore[import-not-found]
from src.ui.i18n_new import TN  # type: ignore[import-not-found]
from src.ui.widget_fix import apply_widget_fix  # type: ignore[import-not-found]


# ───────────── ICÔNES SVG (utilisées uniquement dans markdown, PAS dans st.button) ─────────────
_SVG = {
    "user": '<svg viewBox="0 0 24 24" width="18" height="18" fill="currentColor"><path d="M12 2a5 5 0 1 0 0 10 5 5 0 0 0 0-10zm0 12c-4.42 0-8 2.24-8 5v1h16v-1c0-2.76-3.58-5-8-5z"/></svg>',
    "comment": '<svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M21 11.5a8.38 8.38 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.38 8.38 0 0 1 3.8-.9h.5a8.48 8.48 0 0 1 8 8v.5z"/></svg>',
    "heart": '<svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"/></svg>',
    "heart_fill": '<svg viewBox="0 0 24 24" width="17" height="17" fill="#f91880" stroke="#f91880" stroke-width="1.8"><path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"/></svg>',
    "bookmark": '<svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M19 21l-7-5-7 5V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2z"/></svg>',
    "plus": '<svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="2"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>',
    "flag": '<svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M4 15s1-1 4-1 5 2 8 2 4-1 4-1V3s-1 1-4 1-5-2-8-2-4 1-4 1z"/><line x1="4" y1="22" x2="4" y2="15"/></svg>',
    "trash": '<svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="1.8"><polyline points="3 6 5 6 21 6"/><path d="M19 6l-1 14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2L5 6"/><path d="M10 11v6M14 11v6"/><path d="M9 6V4a1 1 0 0 1 1-1h4a1 1 0 0 1 1 1v2"/></svg>',
    "send": '<svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="1.8"><line x1="22" y1="2" x2="11" y2="13"/><polygon points="22 2 15 22 11 13 2 9 22 2"/></svg>',
    "friend": '<svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>',
    "hourglass": '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M6 2h12v4l-6 6 6 6v4H6v-4l6-6-6-6z"/></svg>',
    "eye_off": '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94"/><path d="M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19"/><line x1="1" y1="1" x2="23" y2="23"/></svg>',
    "globe": '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="12" cy="12" r="10"/><line x1="2" y1="12" x2="22" y2="12"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/></svg>',
    "check": '<svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="2"><polyline points="20 6 9 17 4 12"/></svg>',
    "x": '<svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="2"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>',
}

_SORT_LABELS = {"recent": "🕐 Récents", "popular": "🔥 Populaires", "friends": "👥 Amis"}


def _fmt_sort(s: str) -> str:
    return _SORT_LABELS.get(s, s)


def _fmt_tag(t: str) -> str:
    return f"#{t}" if t else "🏷️ Tous les tags"


def _ic(name: str) -> str:
    return _SVG.get(name, "")


def _initials(name: str) -> str:
    parts = [p for p in str(name or "").replace("_", " ").split() if p]
    if not parts:
        return "?"
    return (parts[0][0] + (parts[-1][0] if len(parts) > 1 else "")).upper()


def _avatar_html(name: str, url: str = "", size: int = 40) -> str:
    """Avatar : photo de profil si disponible, sinon initiales dans un cercle."""
    if url:
        return (
            f"<img src='{url}' alt='{name}' "
            f"style='width:{size}px;height:{size}px;border-radius:50%;object-fit:cover;"
            f"border:1px solid var(--vs-border,rgba(128,128,128,.3));'/>"
        )
    init = _initials(name)
    return (
        f"<div style='width:{size}px;height:{size}px;border-radius:50%;"
        f"background:linear-gradient(135deg,#2E6DB4,#34D399);color:#fff;"
        f"display:flex;align-items:center;justify-content:center;"
        f"font-weight:800;font-size:{max(12, size//2.6)}px;letter-spacing:.02em;'>"
        f"{init}</div>"
    )


# ───────────── CSS : s'adapte au thème de l'app (--vs-*) ─────────────
_CSS = """
<style>
    /* Variables héritées du thème de l'application (fallback si absentes) */
    .vs-social {
        --vs-bg: var(--background-color, #ffffff);
        --vs-surface: var(--secondary-background-color, #f7f9fc);
        --vs-text: var(--text-color, #0f1a2e);
        --vs-soft: var(--vs-text);
        --vs-border: rgba(128,128,128,.22);
        --vs-accent: #2E6DB4;
        --vs-like: #f91880;
        --vs-radius: 16px;
    }
    /* Carte de post : épurée, sans bordure lourde, adaptée au thème */
    .vs-post {
        background: var(--vs-bg);
        border: 1px solid var(--vs-border);
        border-radius: var(--vs-radius);
        padding: 14px 16px 8px 16px;
        margin-bottom: 12px;
    }
    .vs-post-head { display:flex; gap:12px; align-items:flex-start; }
    .vs-post-av { flex:none; }
    .vs-post-body { flex:1; min-width:0; }
    .vs-post-author { font-weight:700; font-size:.95rem; color:var(--vs-text); }
    .vs-post-date { font-size:.78rem; opacity:.65; margin-left:6px; }
    .vs-post-title { font-weight:700; font-size:1rem; margin:2px 0 6px; color:var(--vs-text); }
    .vs-post-tags { font-size:.82rem; color:var(--vs-accent); margin-bottom:6px; }
    .vs-post-tag { margin-right:8px; }
    .vs-post-note { font-size:.9rem; line-height:1.55; margin-bottom:4px; color:var(--vs-text); }
    .vs-post-sep { border:none; border-top:1px solid var(--vs-border); margin:10px 0 6px; }

    /* Barre d'actions : boutons discrets, sans SVG dans le libellé */
    .vs-post-actions button {
        background: transparent !important;
        border: 1px solid transparent !important;
        color: var(--vs-soft) !important;
        opacity: .75;
        padding: 4px 8px !important;
        min-height: 32px !important;
        font-size: .82rem !important;
        font-weight: 600 !important;
        border-radius: 999px !important;
        box-shadow: none !important;
    }
    .vs-post-actions button:hover {
        opacity: 1;
        background: rgba(46,109,180,.10) !important;
        color: var(--vs-accent) !important;
    }
    .vs-post-actions button:focus { box-shadow: none !important; }

    /* Commentaires */
    .vs-cm { display:flex; gap:10px; padding:8px 0; border-top:1px solid var(--vs-border); }
    .vs-cm-body { flex:1; min-width:0; }
    .vs-cm-author { font-weight:700; font-size:.82rem; }
    .vs-cm-date { font-size:.72rem; opacity:.6; margin-left:6px; }
    .vs-cm-text { font-size:.86rem; line-height:1.45; margin-top:2px; }

    /* En-tête de page */
    .vs-page-title { font-size:1.6rem; font-weight:800; margin-bottom:.15rem; }
    .vs-page-sub { opacity:.7; font-size:.9rem; margin-bottom:.6rem; }

    /* Conteneur centré façon fil */
    .vs-feed-wrap { max-width: 780px; margin: 0 auto; }
</style>
"""


def _save_to_history(user: str, p: dict) -> bool:
    rec = {"video_id": p["video_id"], "title": p["title"], "lang": p.get("lang", "unknown"), "notes": p["notes"],
           "keywords": p.get("tags", []), "questions": [], "total_words": 0, "num_chunks": 0, "processing_time": 0}
    try:
        try:
            from src.ui.fast import save_analysis  # type: ignore[import-not-found]
        except Exception:
            from src.history_manager import save_analysis  # type: ignore[import-not-found]
        save_analysis(user, rec)
        return True
    except Exception:
        return False


def _share_msg(code: str) -> str:
    return {"ok": TN("n_so_shared"), "already": TN("n_so_already"), "empty": TN("n_so_empty"),
            "limit": TN("n_so_limit", n=so.SHARE_LIMIT_FREE)}.get(code, code)


def _user_avatar_url(user: str) -> str:
    """Récupère l'URL de l'avatar de l'utilisateur depuis la session si disponible."""
    try:
        prof = st.session_state.get("profile") or {}
        url = prof.get("avatar") or prof.get("avatar_url") or ""
        if url:
            return url
        # clés éventuelles dans d'autres parties de l'app
        for k in ("avatar", "avatar_url", "user_avatar", "picture"):
            v = st.session_state.get(k)
            if isinstance(v, str) and v:
                return v
    except Exception:
        pass
    return ""


# ───────────── bouton de partage (analyse / historique) ─────────────
def render_share_button(record: dict, tier: int, user: str, key: str = "") -> None:
    if not record or not user:
        return
    vid = record.get("video_id", "x")
    k = f"shr_{key or vid}"
    if so.is_shared(user, vid):
        st.markdown(
            f"<div style='display:flex;align-items:center;gap:6px;font-size:.85rem;opacity:.8;'>"
            f"{_ic('globe')} {TN('n_so_is_shared')}</div>",
            unsafe_allow_html=True,
        )
        return
    if st.button("🌍 " + TN("n_so_share"), key=k, use_container_width=True):
        ok, code = so.share_post(user, tier, record)
        (st.success if ok else st.warning)(_share_msg(code))
        if ok:
            st.rerun()


# ───────────── CARTE D'UN RÉSUMÉ (style fil, thème de l'app) ─────────────
def _post_card(p: dict, user: str, ctx: str) -> None:
    pid = p["id"]
    k = f"{ctx}_{pid}"

    av_url = _user_avatar_url(p["author"]) if p["author"] != user else _user_avatar_url(user)
    avatar = _avatar_html(p["author"], av_url, 40)

    with st.container():
        st.markdown("<div class='vs-post'>", unsafe_allow_html=True)

        c_av, c_body = st.columns([1, 11])
        with c_av:
            st.markdown(f"<div class='vs-post-av'>{avatar}</div>", unsafe_allow_html=True)

        with c_body:
            st.markdown(
                f"<div class='vs-post-head'><div class='vs-post-body'>"
                f"<span class='vs-post-author'>{p['author']}</span>"
                f"<span class='vs-post-date'>· {p['created'][:10]}</span>"
                f"<div class='vs-post-title'>{p['title'] or p['video_id']}</div>"
                + (
                    "<div class='vs-post-tags'>"
                    + " ".join(f"<span class='vs-post-tag'>#{t}</span>" for t in p["tags"])
                    + "</div>"
                    if p.get("tags") else ""
                )
                + "</div></div>",
                unsafe_allow_html=True,
            )

            for n in p["notes"][:3]:
                st.markdown(f"<div class='vs-post-note'>• {n}</div>", unsafe_allow_html=True)
            if len(p["notes"]) > 3:
                with st.expander(f"Voir {len(p['notes']) - 3} notes supplémentaires"):
                    for n in p["notes"][3:]:
                        st.markdown(f"<div class='vs-post-note'>• {n}</div>", unsafe_allow_html=True)

            # Actions (libellés emoji simples car st.button n'accepte pas de HTML)
            st.markdown("<div class='vs-post-actions'>", unsafe_allow_html=True)
            a1, a2, a3, a4, a5 = st.columns([1, 1, 1, 1, 1])

            with a1:
                if st.button(f"💬 {len(p['comments'])}", key=f"cm_{k}",
                             help="Commenter", use_container_width=True):
                    st.session_state[f"show_cm_{k}"] = not st.session_state.get(f"show_cm_{k}", False)
                    st.rerun()

            liked = user in p["likes"]
            heart = "❤️" if liked else "🤍"
            with a2:
                if st.button(f"{heart} {len(p['likes'])}", key=f"lk_{k}",
                             help="J'aime", use_container_width=True):
                    so.toggle_like(user, pid)
                    st.rerun()

            with a3:
                if p["author"] != user:
                    if st.button("🔖", key=f"sv_{k}", help="Enregistrer", use_container_width=True):
                        st.toast(TN("n_so_saved") if _save_to_history(user, p) else TN("n_so_save_fail"))
                else:
                    st.write("")

            with a4:
                if p["author"] != user:
                    rel = so.relation(user, p["author"])
                    if rel == "none":
                        if st.button("➕", key=f"ad_{k}", help="Ajouter ami", use_container_width=True):
                            so.send_request(user, p["author"])
                            st.toast(TN("n_so_req_sent"))
                            st.rerun()
                    elif rel == "friend":
                        st.markdown(f"<div style='display:flex;align-items:center;height:32px;opacity:.8;'>{_ic('friend')}</div>", unsafe_allow_html=True)
                    else:
                        st.markdown(f"<div style='display:flex;align-items:center;height:32px;opacity:.8;'>{_ic('hourglass')}</div>", unsafe_allow_html=True)
                else:
                    st.write("")

            with a5:
                if p["author"] != user:
                    if st.button("🚩", key=f"rp_{k}", help="Signaler", use_container_width=True):
                        so.report(user, pid)
                        st.toast(TN("n_so_reported"))
                else:
                    if st.button("🗑️", key=f"rm_{k}", help="Supprimer", use_container_width=True):
                        so.unshare(user, pid)
                        st.rerun()

            st.markdown("</div>", unsafe_allow_html=True)

            # Commentaires
            show_cm = st.session_state.get(f"show_cm_{k}", False)
            if show_cm or p["comments"]:
                for cm in p["comments"][-20:]:
                    cm_av = _avatar_html(cm["user"], _user_avatar_url(cm["user"]), 28)
                    r1, r2 = st.columns([11, 1])
                    with r1:
                        st.markdown(
                            f"<div class='vs-cm'>"
                            f"<div class='vs-post-av'>{cm_av}</div>"
                            f"<div class='vs-cm-body'>"
                            f"<span class='vs-cm-author'>{cm['user']}</span>"
                            f"<span class='vs-cm-date'>· {cm['ts'][:10]}</span>"
                            f"<div class='vs-cm-text'>{cm['text']}</div>"
                            f"</div></div>",
                            unsafe_allow_html=True,
                        )
                    with r2:
                        if cm["user"] == user or p["author"] == user:
                            if st.button("✕", key=f"dc_{k}_{cm['id']}", help="Supprimer"):
                                so.delete_comment(user, pid, cm["id"])
                                st.rerun()

                with st.form(f"cf_{k}", clear_on_submit=True):
                    col_c_in, col_c_btn = st.columns([11, 1])
                    with col_c_in:
                        txt = st.text_input(
                            "Commenter...",
                            max_chars=so.MAX_COMMENT,
                            key=f"ct_{k}",
                            label_visibility="collapsed",
                            placeholder="Postez votre réponse...",
                        )
                    with col_c_btn:
                        submitted = st.form_submit_button("➤")
                    if submitted and txt.strip():
                        ok, code = so.add_comment(user, pid, txt)
                        if ok:
                            st.rerun()
                        elif code == "limit":
                            st.warning(TN("n_so_comment_limit"))

        st.markdown("</div>", unsafe_allow_html=True)


# ───────────── ONGLETS ─────────────
def _tab_feed(user: str) -> None:
    c1, c2, c3 = st.columns([2.2, 1.6, 1.6])
    with c1:
        q = st.text_input("Recherche", key="so_q", label_visibility="collapsed", placeholder="Rechercher...")
    with c2:
        sort = st.selectbox(
            "Tri", options=["recent", "popular", "friends"], key="so_sort",
            label_visibility="collapsed", format_func=_fmt_sort,
        )
    with c3:
        tags = so.top_tags()
        tag = st.selectbox(
            "Tag", options=[""] + tags, key="so_tag",
            label_visibility="collapsed", format_func=_fmt_tag,
        )

    authors = so.friends_of(user) if sort == "friends" else None
    posts = so.feed(q, tag, "popular" if sort == "popular" else "recent", authors)

    if not posts:
        st.info(TN("n_so_nofeed") if sort != "friends" else TN("n_so_nofriendfeed"))
        return

    st.markdown("<div class='vs-feed-wrap'>", unsafe_allow_html=True)
    for p in posts:
        _post_card(p, user, "f")
    st.markdown("</div>", unsafe_allow_html=True)


def _tab_friends(user: str) -> None:
    req = so.requests_of(user)
    if req["incoming"]:
        st.markdown("#### " + TN("n_so_incoming", n=len(req["incoming"])))
        for u in req["incoming"]:
            a, b, c = st.columns([4, 1, 1])
            a.markdown(f"{_avatar_html(u, _user_avatar_url(u), 28)} **{u}**", unsafe_allow_html=True)
            if b.button("✓", key=f"ac_{u}", help=TN("n_so_accept")):
                so.accept(user, u)
                st.rerun()
            if c.button("✕", key=f"dn_{u}", help=TN("n_so_decline")):
                so.decline(user, u)
                st.rerun()
    st.markdown("#### " + TN("n_so_find"))
    q = st.text_input(TN("n_so_find_ph"), key="so_find", label_visibility="collapsed",
                      placeholder=TN("n_so_find_ph"))
    for u in so.search_users(user, q):
        a, b = st.columns([4, 2])
        a.markdown(f"{_avatar_html(u, _user_avatar_url(u), 28)} **{u}**", unsafe_allow_html=True)
        rel = so.relation(user, u)
        if rel == "none":
            if b.button("➕ " + TN("n_so_add"), key=f"fa_{u}", use_container_width=True):
                so.send_request(user, u)
                st.rerun()
        else:
            b.markdown(
                f"<div style='display:flex;align-items:center;gap:6px;opacity:.8;'>"
                f"{_ic('friend') if rel == 'friend' else _ic('hourglass')} "
                f"{TN('n_so_friend') if rel == 'friend' else TN('n_so_pending')}"
                f"</div>",
                unsafe_allow_html=True,
            )
    fr = so.friends_of(user)
    st.markdown("#### " + TN("n_so_my_friends", n=len(fr)))
    if not fr:
        st.caption(TN("n_so_no_friends"))
    for u in fr:
        a, b = st.columns([5, 1])
        a.markdown(
            f"{_avatar_html(u, _user_avatar_url(u), 28)} **{u}** · {TN('n_so_posts_n', n=len(so.my_posts(u)))}",
            unsafe_allow_html=True,
        )
        if b.button("✕", key=f"rf_{u}", help=TN("n_so_remove")):
            so.remove_friend(user, u)
            st.rerun()
    if req["outgoing"]:
        st.caption(TN("n_so_outgoing", names=", ".join(req["outgoing"])))


def _tab_mine(user: str, tier: int) -> None:
    mine = so.my_posts(user)
    s = so.stats(user)
    c1, c2, c3 = st.columns(3)
    c1.metric(TN("n_so_m_posts"), s["posts"])
    c2.metric(TN("n_so_m_likes"), s["likes"])
    c3.metric(TN("n_so_m_friends"), s["friends"])
    if tier < 1:
        st.caption(TN("n_so_quota", used=len(mine), n=so.SHARE_LIMIT_FREE))
    if not mine:
        st.info(TN("n_so_nomine"))
    st.markdown("<div class='vs-feed-wrap'>", unsafe_allow_html=True)
    for p in mine:
        _post_card(p, user, "m")
    st.markdown("</div>", unsafe_allow_html=True)


def render_social(user: str, tier: int = 0) -> None:
    apply_widget_fix()
    st.markdown(_CSS, unsafe_allow_html=True)
    st.markdown("<div class='vs-social'>", unsafe_allow_html=True)
    st.markdown(f"<div class='vs-page-title'>🌍 {TN('n_so_title')}</div>", unsafe_allow_html=True)
    st.markdown(f"<div class='vs-page-sub'>{TN('n_so_sub')}</div>", unsafe_allow_html=True)
    try:
        from src.ui.help_assistant import render_help_hint  # type: ignore[import-not-found]
        render_help_hint("communaute")
    except Exception:
        pass
    req_n = len(so.requests_of(user)["incoming"])
    t1, t2, t3 = st.tabs([
        TN("n_so_tab_feed"),
        TN("n_so_tab_friends") + (f" ({req_n})" if req_n else ""),
        TN("n_so_tab_mine"),
    ])
    with t1:
        _tab_feed(user)
    with t2:
        _tab_friends(user)
    with t3:
        _tab_mine(user, tier)
    st.markdown("</div>", unsafe_allow_html=True)


# ───────────── admin : modération ─────────────
def render_social_admin() -> None:
    st.markdown(f"#### {_ic('flag')} " + TN("n_so_admin_title"), unsafe_allow_html=True)
    rp = so.reported_posts()
    if not rp:
        st.caption(TN("n_so_admin_none"))
    for p in rp:
        with st.container(border=True):
            hidden = f"{_ic('eye_off')} " + TN("n_so_hidden") if p["hidden"] else ""
            st.markdown(
                f"**{p['title']}** — {p['author']} · {hidden} · {_ic('flag')} {len(p['reports'])}",
                unsafe_allow_html=True,
            )
            st.caption(" | ".join(p["notes"][:2])[:200])
            a, b = st.columns(2)
            if a.button("✓ " + TN("n_so_admin_keep"), key=f"ak_{p['id']}", use_container_width=True):
                so.restore(p["id"])
                st.rerun()
            if b.button("🗑️ " + TN("n_so_admin_del"), key=f"ad_{p['id']}", use_container_width=True):
                so.unshare("", p["id"], admin=True)
                st.rerun()