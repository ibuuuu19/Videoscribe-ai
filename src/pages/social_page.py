"""
Communauté : fil de résumés partagés, amis, mes partages. Page « communaute ».

    from src.pages.social_page import render_social, render_share_button, render_social_admin
    render_social(user, tier)                               # page entière
    render_share_button(record, tier, user)                 # bouton « Partager » (analyse / historique)
    render_social_admin()                                   # onglet admin : signalements
"""

import streamlit as st

from src import social as so  # type: ignore[import-not-found]
from src.ui.i18n_new import TN  # type: ignore[import-not-found]
from src.ui.widget_fix import apply_widget_fix  # type: ignore[import-not-found]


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
        st.caption("🌍 " + TN("n_so_is_shared"))
        return
    if st.button("🌍 " + TN("n_so_share"), key=k, use_container_width=True):
        ok, code = so.share_post(user, tier, record)
        (st.success if ok else st.warning)(_share_msg(code))
        if ok:
            st.rerun()


# ───────────── carte d'un résumé ─────────────
def _post_card(p: dict, user: str, ctx: str) -> None:
    pid = p["id"]
    k = f"{ctx}_{pid}"
    with st.container(border=True, key=f"pc_{k}"):
        st.markdown(f"**{p['title'] or p['video_id']}**")
        st.caption(f"👤 {p['author']} · {p['created'][:10]}  " + " ".join(f"`#{t}`" for t in p["tags"]))
        shown = p["notes"][:3]
        for n in shown:
            st.markdown(f"- {n}")
        if len(p["notes"]) > 3:
            with st.expander(TN("n_so_more", n=len(p["notes"]) - 3)):
                for n in p["notes"][3:]:
                    st.markdown(f"- {n}")
        liked = user in p["likes"]
        c = st.columns([1, 1, 1, 1])
        if c[0].button(("❤️ " if liked else "🤍 ") + str(len(p["likes"])), key=f"lk_{k}", use_container_width=True):
            so.toggle_like(user, pid)
            st.rerun()
        if p["author"] != user and c[1].button("📥 " + TN("n_so_save"), key=f"sv_{k}", use_container_width=True):
            st.toast(TN("n_so_saved") if _save_to_history(user, p) else TN("n_so_save_fail"))
        if p["author"] != user:
            rel = so.relation(user, p["author"])
            if rel == "none" and c[2].button("➕ " + TN("n_so_add"), key=f"ad_{k}", use_container_width=True):
                so.send_request(user, p["author"])
                st.toast(TN("n_so_req_sent"))
                st.rerun()
            elif rel == "friend":
                c[2].caption("🤝 " + TN("n_so_friend"))
            elif rel in ("outgoing", "incoming"):
                c[2].caption("⏳ " + TN("n_so_pending"))
            if c[3].button("🚩", key=f"rp_{k}", help=TN("n_so_report"), use_container_width=True):
                so.report(user, pid)
                st.toast(TN("n_so_reported"))
        else:
            if c[3].button("🗑️", key=f"rm_{k}", help=TN("n_so_unshare"), use_container_width=True):
                so.unshare(user, pid)
                st.rerun()
        with st.expander("💬 " + TN("n_so_comments", n=len(p["comments"]))):
            for cm in p["comments"][-20:]:
                r1, r2 = st.columns([8, 1])
                r1.markdown(f"**{cm['user']}** · <small>{cm['ts'][:10]}</small>  \n{cm['text']}", unsafe_allow_html=True)
                if cm["user"] == user or p["author"] == user:
                    if r2.button("✕", key=f"dc_{k}_{cm['id']}"):
                        so.delete_comment(user, pid, cm["id"])
                        st.rerun()
            with st.form(f"cf_{k}", clear_on_submit=True):
                txt = st.text_input(TN("n_so_comment_ph"), max_chars=so.MAX_COMMENT, key=f"ct_{k}", label_visibility="collapsed",
                                    placeholder=TN("n_so_comment_ph"))
                if st.form_submit_button(TN("n_so_send")):
                    ok, code = so.add_comment(user, pid, txt)
                    if ok:
                        st.rerun()
                    elif code == "limit":
                        st.warning(TN("n_so_comment_limit"))


# ───────────── onglets ─────────────
def _tab_feed(user: str) -> None:
    c1, c2, c3 = st.columns([3, 2, 2])
    q = c1.text_input(TN("n_so_search"), key="so_q", label_visibility="collapsed", placeholder="🔎 " + TN("n_so_search"))
    sort = c2.selectbox("sort", ["recent", "popular", "friends"], key="so_sort", label_visibility="collapsed",
                        format_func=lambda s: TN(f"n_so_sort_{s}"))
    tags = so.top_tags()
    tag = c3.selectbox("tag", [""] + tags, key="so_tag", label_visibility="collapsed",
                       format_func=lambda t: "#" + t if t else TN("n_so_all_tags"))
    authors = so.friends_of(user) if sort == "friends" else None
    posts = so.feed(q, tag, "popular" if sort == "popular" else "recent", authors)
    if not posts:
        st.info(TN("n_so_nofeed") if sort != "friends" else TN("n_so_nofriendfeed"))
    for p in posts:
        _post_card(p, user, "f")


def _tab_friends(user: str) -> None:
    req = so.requests_of(user)
    if req["incoming"]:
        st.markdown("#### " + TN("n_so_incoming", n=len(req["incoming"])))
        for u in req["incoming"]:
            a, b, c = st.columns([4, 1, 1])
            a.markdown(f"👤 **{u}**")
            if b.button("✓", key=f"ac_{u}", help=TN("n_so_accept")):
                so.accept(user, u)
                st.rerun()
            if c.button("✕", key=f"dn_{u}", help=TN("n_so_decline")):
                so.decline(user, u)
                st.rerun()
    st.markdown("#### " + TN("n_so_find"))
    q = st.text_input(TN("n_so_find_ph"), key="so_find", label_visibility="collapsed", placeholder="🔎 " + TN("n_so_find_ph"))
    for u in so.search_users(user, q):
        a, b = st.columns([4, 2])
        a.markdown(f"👤 **{u}**")
        rel = so.relation(user, u)
        if rel == "none":
            if b.button("➕ " + TN("n_so_add"), key=f"fa_{u}", use_container_width=True):
                so.send_request(user, u)
                st.rerun()
        else:
            b.caption({"friend": "🤝 " + TN("n_so_friend"), "outgoing": "⏳ " + TN("n_so_pending"),
                       "incoming": "⏳ " + TN("n_so_pending")}.get(rel, ""))
    fr = so.friends_of(user)
    st.markdown("#### " + TN("n_so_my_friends", n=len(fr)))
    if not fr:
        st.caption(TN("n_so_no_friends"))
    for u in fr:
        a, b = st.columns([5, 1])
        a.markdown(f"🤝 **{u}** · {TN('n_so_posts_n', n=len(so.my_posts(u)))}")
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
    st.markdown("## 🌍 " + TN("n_so_title"))
    st.caption(TN("n_so_sub"))
    try:
        from src.ui.help_assistant import render_help_hint  # type: ignore[import-not-found]
        render_help_hint("communaute")
    except Exception:
        pass
    req_n = len(so.requests_of(user)["incoming"])
    t1, t2, t3 = st.tabs([TN("n_so_tab_feed"), TN("n_so_tab_friends") + (f" ({req_n})" if req_n else ""), TN("n_so_tab_mine")])
    with t1:
        _tab_feed(user)
    with t2:
        _tab_friends(user)
    with t3:
        _tab_mine(user, tier)


# ───────────── admin : modération ─────────────
def render_social_admin() -> None:
    st.markdown("#### 🚩 " + TN("n_so_admin_title"))
    rp = so.reported_posts()
    if not rp:
        st.caption(TN("n_so_admin_none"))
    for p in rp:
        with st.container(border=True):
            st.markdown(f"**{p['title']}** — {p['author']} · {'🙈 ' + TN('n_so_hidden') if p['hidden'] else ''} · 🚩 {len(p['reports'])}")
            st.caption(" | ".join(p["notes"][:2])[:200])
            a, b = st.columns(2)
            if a.button(TN("n_so_admin_keep"), key=f"ak_{p['id']}", use_container_width=True):
                so.restore(p["id"])
                st.rerun()
            if b.button(TN("n_so_admin_del"), key=f"ad_{p['id']}", use_container_width=True):
                so.unshare("", p["id"], admin=True)
                st.rerun()