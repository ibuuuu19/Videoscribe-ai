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


# ───────────── ICÔNES SVG (style X/Twitter) ─────────────
_SVG = {
    "user": '<svg viewBox="0 0 24 24" width="20" height="20" fill="currentColor"><path d="M12 2a5 5 0 1 0 0 10 5 5 0 0 0 0-10zm0 12c-4.42 0-8 2.24-8 5v1h16v-1c0-2.76-3.58-5-8-5z"/></svg>',
    "comment": '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M21 11.5a8.38 8.38 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.38 8.38 0 0 1 3.8-.9h.5a8.48 8.48 0 0 1 8 8v.5z"/></svg>',
    "heart": '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"/></svg>',
    "heart_fill": '<svg viewBox="0 0 24 24" width="18" height="18" fill="#f91880" stroke="#f91880" stroke-width="1.8"><path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"/></svg>',
    "bookmark": '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M19 21l-7-5-7 5V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2z"/></svg>',
    "plus": '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>',
    "flag": '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M4 15s1-1 4-1 5 2 8 2 4-1 4-1V3s-1 1-4 1-5-2-8-2-4 1-4 1z"/><line x1="4" y1="22" x2="4" y2="15"/></svg>',
    "trash": '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8"><polyline points="3 6 5 6 21 6"/><path d="M19 6l-1 14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2L5 6"/><path d="M10 11v6M14 11v6"/><path d="M9 6V4a1 1 0 0 1 1-1h4a1 1 0 0 1 1 1v2"/></svg>',
    "send": '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8"><line x1="22" y1="2" x2="11" y2="13"/><polygon points="22 2 15 22 11 13 2 9 22 2"/></svg>',
    "search": '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>',
    "friend": '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>',
    "clock": '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>',
    "flame": '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M8.5 14.5A2.5 2.5 0 0 0 11 12c0-1.38-.5-2-1-3-1.072-2.143-.224-4.054 2-6 .5 2.5 2 4.9 4 6.5 2 1.6 3 3.5 3 5.5a7 7 0 1 1-14 0c0-1.153.433-2.294 1-3a2.5 2.5 0 0 0 2.5 2.5z"/></svg>',
    "tag": '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M20.59 13.41l-7.17 7.17a2 2 0 0 1-2.83 0L2 12V2h10l8.59 8.59a2 2 0 0 1 0 2.82z"/><line x1="7" y1="7" x2="7.01" y2="7"/></svg>',
    "check": '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2"><polyline points="20 6 9 17 4 12"/></svg>',
    "x": '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>',
    "hourglass": '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M6 2h12v4l-6 6 6 6v4H6v-4l6-6-6-6z"/></svg>',
    "eye_off": '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94"/><path d="M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19"/><line x1="1" y1="1" x2="23" y2="23"/></svg>',
    "globe": '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="12" cy="12" r="10"/><line x1="2" y1="12" x2="22" y2="12"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/></svg>',
}

_SORT_LABELS = {
    "recent": "🕐 Récents",
    "popular": "🔥 Populaires",
    "friends": "👥 Amis",
}


def _fmt_sort(s: str) -> str:
    return _SORT_LABELS.get(s, s)


def _fmt_tag(t: str) -> str:
    return f"#{t}" if t else "🏷️ Tous les tags"


def _ic(name: str) -> str:
    """Retourne le SVG inline."""
    return _SVG.get(name, "")


# ───────────── CSS GLOBAL (style X, forcé !important) ─────────────
_CSS = """
<style>
    .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
        background-color: #000000 !important;
        color: #e7e9ea !important;
    }
    [data-testid="stSidebar"] { background-color: #000000 !important; }
    .stMarkdown, .stText, .stCaption, p, span, label, div {
        color: #e7e9ea;
    }
    .stTextInput input, .stSelectbox > div > div {
        background-color: #16181c !important;
        color: #e7e9ea !important;
        border-color: #2f3336 !important;
    }
    hr { border-color: #2f3336 !important; }
    .x-avatar {
        width: 40px; height: 40px; background: #2f3336; border-radius: 50%;
        display: flex; align-items: center; justify-content: center;
        color: #71767b;
    }
    .x-avatar-sm {
        width: 32px; height: 32px; background: #2f3336; border-radius: 50%;
        display: flex; align-items: center; justify-content: center;
        color: #71767b;
    }
    .x-header { display: flex; align-items: center; gap: 8px; }
    .x-author { color: #e7e9ea; font-size: 15px; font-weight: 700; }
    .x-date { color: #71767b; font-size: 14px; }
    .x-title { color: #e7e9ea; font-size: 15px; font-weight: 700; margin: 4px 0 8px 0; }
    .x-text { color: #e7e9ea; font-size: 14px; line-height: 1.5; margin-bottom: 2px; }
    .x-tag { color: #1d9bf0; font-size: 14px; }
    .x-sep { border-color: #2f3336; margin: 8px 0; }
    .x-inline-icon { display: inline-flex; vertical-align: middle; color: #71767b; }
    .x-inline-icon svg { margin-right: 4px; }

    /* Boutons d'action style X (sans SVG dans le libellé) */
    .x-action-row button {
        background: transparent !important;
        border: none !important;
        color: #71767b !important;
        padding: 4px 8px !important;
        min-height: 32px !important;
        font-size: 13px !important;
        font-weight: 600 !important;
        border-radius: 999px !important;
    }
    .x-action-row button:hover {
        background: rgba(29, 155, 240, 0.10) !important;
        color: #1d9bf0 !important;
    }
    .x-action-row button:focus { box-shadow: none !important; }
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


# ───────────── bouton de partage (analyse / historique) ─────────────
def render_share_button(record: dict, tier: int, user: str, key: str = "") -> None:
    if not record or not user:
        return
    vid = record.get("video_id", "x")
    k = f"shr_{key or vid}"
    if so.is_shared(user, vid):
        # st.caption n'interprète pas le HTML → on utilise st.markdown
        st.markdown(
            f"<div class='x-inline-icon'>{_ic('globe')} {TN('n_so_is_shared')}</div>",
            unsafe_allow_html=True,
        )
        return
    # st.button n'interprète pas le HTML/SVG → libellé emoji simple
    if st.button("🌍 " + TN("n_so_share"), key=k, use_container_width=True):
        ok, code = so.share_post(user, tier, record)
        (st.success if ok else st.warning)(_share_msg(code))
        if ok:
            st.rerun()


# ───────────── CARTE STYLE X (TWITTER) ─────────────
def _post_card(p: dict, user: str, ctx: str) -> None:
    pid = p["id"]
    k = f"{ctx}_{pid}"

    with st.container():
        col_av, col_content = st.columns([1, 11])

        with col_av:
            st.markdown(
                f"<div class='x-avatar'>{_ic('user')}</div>",
                unsafe_allow_html=True
            )

        with col_content:
            st.markdown(
                f"<div class='x-header'>"
                f"<span class='x-author'>{p['author']}</span>"
                f"<span class='x-date'>· {p['created'][:10]}</span>"
                f"</div>",
                unsafe_allow_html=True
            )
            st.markdown(
                f"<div class='x-title'>{p['title'] or p['video_id']}</div>",
                unsafe_allow_html=True
            )
            if p.get("tags"):
                tags_html = " ".join(
                    f"<span class='x-tag'>#{t}</span>" for t in p["tags"]
                )
                st.markdown(f"<div style='margin-bottom:8px;'>{tags_html}</div>", unsafe_allow_html=True)

            for n in p["notes"][:3]:
                st.markdown(f"<div class='x-text'>• {n}</div>", unsafe_allow_html=True)
            if len(p["notes"]) > 3:
                with st.expander(f"Voir {len(p['notes']) - 3} notes supplémentaires"):
                    for n in p["notes"][3:]:
                        st.markdown(f"<div class='x-text'>• {n}</div>", unsafe_allow_html=True)

            # ─── Barre d'actions style X ───
            # ⚠️ st.button n'interprète pas le HTML/SVG → on utilise des emojis simples
            # dans les libellés, et on stylise via CSS .x-action-row
            st.markdown("<div class='x-action-row'>", unsafe_allow_html=True)
            a1, a2, a3, a4 = st.columns([1, 1, 1, 1])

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
                    if st.button("🔖", key=f"sv_{k}",
                                 help="Enregistrer", use_container_width=True):
                        st.toast(TN("n_so_saved") if _save_to_history(user, p) else TN("n_so_save_fail"))

            with a4:
                if p["author"] != user:
                    rel = so.relation(user, p["author"])
                    if rel == "none":
                        if st.button("➕", key=f"ad_{k}",
                                     help="Ajouter ami", use_container_width=True):
                            so.send_request(user, p["author"])
                            st.toast(TN("n_so_req_sent"))
                            st.rerun()
                    elif rel == "friend":
                        st.markdown(f"<div class='x-inline-icon'>{_ic('friend')}</div>", unsafe_allow_html=True)
                    elif rel in ("outgoing", "incoming"):
                        st.markdown(f"<div class='x-inline-icon'>{_ic('hourglass')}</div>", unsafe_allow_html=True)
                    if st.button("🚩", key=f"rp_{k}",
                                 help="Signaler", use_container_width=True):
                        so.report(user, pid)
                        st.toast(TN("n_so_reported"))
                else:
                    if st.button("🗑️", key=f"rm_{k}",
                                 help="Supprimer", use_container_width=True):
                        so.unshare(user, pid)
                        st.rerun()
            st.markdown("</div>", unsafe_allow_html=True)

            show_cm = st.session_state.get(f"show_cm_{k}", False)
            if show_cm or p["comments"]:
                st.markdown("<hr class='x-sep'>", unsafe_allow_html=True)
                for cm in p["comments"][-20:]:
                    c_av, c_txt = st.columns([1, 11])
                    with c_av:
                        st.markdown(
                            f"<div class='x-avatar-sm'>{_ic('user')}</div>",
                            unsafe_allow_html=True
                        )
                    with c_txt:
                        st.markdown(
                            f"<div class='x-header'>"
                            f"<span class='x-author' style='font-size:13px;'>{cm['user']}</span>"
                            f"<span class='x-date' style='font-size:12px;'>· {cm['ts'][:10]}</span>"
                            f"</div>"
                            f"<div class='x-text'>{cm['text']}</div>",
                            unsafe_allow_html=True
                        )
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
                            placeholder="Postez votre réponse..."
                        )
                    with col_c_btn:
                        submitted = st.form_submit_button("➤")
                    if submitted and txt.strip():
                        ok, code = so.add_comment(user, pid, txt)
                        if ok:
                            st.rerun()
                        elif code == "limit":
                            st.warning(TN("n_so_comment_limit"))

        st.markdown("<hr class='x-sep'>", unsafe_allow_html=True)


# ───────────── ONGLETS ─────────────
def _tab_feed(user: str) -> None:
    c1, c2, c3 = st.columns([2, 2, 2])
    with c1:
        q = st.text_input(
            "Recherche",
            key="so_q",
            label_visibility="collapsed",
            placeholder="Rechercher...",
        )
    with c2:
        sort = st.selectbox(
            "Tri",
            options=["recent", "popular", "friends"],
            key="so_sort",
            label_visibility="collapsed",
            format_func=_fmt_sort,
        )
    with c3:
        tags = so.top_tags()
        tag = st.selectbox(
            "Tag",
            options=[""] + tags,
            key="so_tag",
            label_visibility="collapsed",
            format_func=_fmt_tag,
        )

    authors = so.friends_of(user) if sort == "friends" else None
    posts = so.feed(q, tag, "popular" if sort == "popular" else "recent", authors)

    if not posts:
        st.info(TN("n_so_nofeed") if sort != "friends" else TN("n_so_nofriendfeed"))
        return

    _, center, _ = st.columns([1, 8, 1])
    with center:
        for p in posts:
            _post_card(p, user, "f")


def _tab_friends(user: str) -> None:
    req = so.requests_of(user)
    if req["incoming"]:
        st.markdown("#### " + TN("n_so_incoming", n=len(req["incoming"])))
        for u in req["incoming"]:
            a, b, c = st.columns([4, 1, 1])
            a.markdown(f"{_ic('user')} **{u}**", unsafe_allow_html=True)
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
        a.markdown(f"{_ic('user')} **{u}**", unsafe_allow_html=True)
        rel = so.relation(user, u)
        if rel == "none":
            if b.button("➕ " + TN("n_so_add"), key=f"fa_{u}", use_container_width=True):
                so.send_request(user, u)
                st.rerun()
        else:
            b.markdown(
                f"<div class='x-inline-icon'>"
                f"{_ic('friend') if rel == 'friend' else _ic('hourglass')} "
                f"{TN('n_so_friend') if rel == 'friend' else TN('n_so_pending')}"
                f"</div>",
                unsafe_allow_html=True
            )
    fr = so.friends_of(user)
    st.markdown("#### " + TN("n_so_my_friends", n=len(fr)))
    if not fr:
        st.caption(TN("n_so_no_friends"))
    for u in fr:
        a, b = st.columns([5, 1])
        a.markdown(
            f"{_ic('friend')} **{u}** · {TN('n_so_posts_n', n=len(so.my_posts(u)))}",
            unsafe_allow_html=True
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
    for p in mine:
        _post_card(p, user, "m")


def render_social(user: str, tier: int = 0) -> None:
    apply_widget_fix()
    st.markdown(_CSS, unsafe_allow_html=True)
    st.markdown(f"## {_ic('globe')} " + TN("n_so_title"), unsafe_allow_html=True)
    st.caption(TN("n_so_sub"))
    try:
        from src.ui.help_assistant import render_help_hint  # type: ignore[import-not-found]
        render_help_hint("communaute")
    except Exception:
        pass
    req_n = len(so.requests_of(user)["incoming"])
    t1, t2, t3 = st.tabs([
        TN("n_so_tab_feed"),
        TN("n_so_tab_friends") + (f" ({req_n})" if req_n else ""),
        TN("n_so_tab_mine")
    ])
    with t1:
        _tab_feed(user)
    with t2:
        _tab_friends(user)
    with t3:
        _tab_mine(user, tier)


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
                f"**{p['title']}** — {p['author']} · {hidden} · "
                f"{_ic('flag')} {len(p['reports'])}",
                unsafe_allow_html=True
            )
            st.caption(" | ".join(p["notes"][:2])[:200])
            a, b = st.columns(2)
            if a.button("✓ " + TN("n_so_admin_keep"), key=f"ak_{p['id']}", use_container_width=True):
                so.restore(p["id"])
                st.rerun()
            if b.button("🗑️ " + TN("n_so_admin_del"), key=f"ad_{p['id']}", use_container_width=True):
                so.unshare("", p["id"], admin=True)
                st.rerun()