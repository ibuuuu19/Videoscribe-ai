"""
Interface de « Communauté+ » (src/community_plus.py) : carte de progression, onglet Pour toi, groupes d'étude + défi,
outils d'un résumé (réactions, réviser, question à l'IA, remix).

Les fonctions reçoivent `post_card` (celle de social_page) pour afficher les posts sans import circulaire.
"""
import html as _h

import streamlit as st

from src import community_plus as cp  # type: ignore[import-not-found]
from src import social as so  # type: ignore[import-not-found]
from src.ui.i18n_new import TN  # type: ignore[import-not-found]

_E = lambda x, quote=False: _h.escape(str(x), quote=quote)  # noqa: E731

CSS = """<style>
.vsx-lv { display:inline-flex; align-items:center; margin-left:6px; padding:0 7px; border-radius:999px; font-size:.66rem; font-weight:800; letter-spacing:.02em;
  color:var(--vsx-acc); border:1px solid color-mix(in srgb,var(--vsx-acc) 45%,transparent); background:color-mix(in srgb,var(--vsx-acc) 10%,transparent); line-height:1.6; vertical-align:middle; }
.vsx-gami { display:flex; align-items:center; gap:1rem; flex-wrap:wrap; padding:.85rem 1rem; border-radius:18px; margin:.2rem 0 .9rem;
  border:1px solid rgba(128,128,128,.25); background:linear-gradient(135deg,color-mix(in srgb,var(--vsx-acc) 10%,transparent),transparent 70%); }
.vsx-flame { display:flex; flex-direction:column; align-items:center; min-width:62px; }
.vsx-flame svg { width:30px; height:30px; } .vsx-flame b { font-size:1.25rem; line-height:1; color:var(--vsx-ink); } .vsx-flame small { color:var(--vsx-mut); font-size:.68rem; font-weight:700; }
.vsx-flame.off svg { filter:grayscale(1); opacity:.45; }
.vsx-lvl { flex:1; min-width:180px; }
.vsx-lvl .n { font-weight:800; color:var(--vsx-ink); font-size:1rem; } .vsx-lvl .x { color:var(--vsx-mut); font-size:.8rem; margin-left:6px; }
.vsx-bar { height:8px; border-radius:99px; background:rgba(128,128,128,.22); overflow:hidden; margin-top:.4rem; }
.vsx-bar i { display:block; height:100%; border-radius:99px; background:linear-gradient(90deg,var(--vsx-acc),color-mix(in srgb,var(--vsx-acc) 55%,#14B8A6)); }
.vsx-bdgs { display:flex; flex-wrap:wrap; gap:.45rem; }
.vsx-bdg { display:inline-flex; align-items:center; gap:6px; padding:3px 10px 3px 4px; border-radius:999px; font-size:.76rem; font-weight:700; color:var(--vsx-ink); border:1px solid rgba(128,128,128,.28); background:rgba(128,128,128,.07); }
.vsx-bdg .ic { width:22px; height:22px; border-radius:50%; display:inline-flex; align-items:center; justify-content:center; color:#fff; }
.vsx-bdg .ic svg { width:13px; height:13px; }
.vsx-bdg.lock { opacity:.5; filter:grayscale(1); }
.vsx-rx { display:flex; flex-wrap:wrap; gap:.4rem; margin:.9rem 0 .2rem 54px; }
.vsx-rx span { font-size:.74rem; font-weight:700; padding:2px 9px; border-radius:999px; color:var(--vsx-mut); border:1px solid rgba(128,128,128,.3); }
.vsx-rx span.on { color:var(--vsx-acc); border-color:color-mix(in srgb,var(--vsx-acc) 55%,transparent); background:color-mix(in srgb,var(--vsx-acc) 9%,transparent); }
.vsx-remix, .vsx-grp { display:inline-flex; align-items:center; gap:5px; font-size:.78rem; font-weight:700; color:var(--vsx-mut); margin:.1rem .6rem .2rem 0; }
.vsx-best { display:inline-flex; align-items:center; gap:4px; font-size:.72rem; font-weight:800; color:#10B981; margin-left:8px; }
.vsx-trend { display:flex; flex-wrap:wrap; gap:.4rem; margin:.2rem 0 .8rem; }
.vsx-grpcard { padding:.8rem 1rem; border-radius:16px; border:1px solid rgba(128,128,128,.25); margin:.4rem 0; }
.vsx-grpcard b { color:var(--vsx-ink); } .vsx-grpcard span { color:var(--vsx-mut); font-size:.85rem; }
.st-key-so_wrap [class*="st-key-tg_"] button, .st-key-so_wrap [class*="st-key-utg_"] button { border-radius:999px !important; min-height:2rem !important; padding:.05rem .8rem !important; font-weight:700; }
.st-key-so_wrap [class*="st-key-tools_"] { display:flex !important; flex-direction:row !important; flex-wrap:nowrap !important; align-items:center !important; gap:0 !important; width:auto !important; flex:0 0 auto !important; }
.st-key-so_wrap [class*="st-key-tools_"] > * { width:auto !important; flex:0 0 auto !important; min-width:0 !important; }
.st-key-so_wrap [class*="st-key-tools_"] [data-testid="stPopover"] { width:auto !important; }
.st-key-so_wrap [class*="st-key-tools_"] [data-testid="stPopover"] button { padding:.15rem .45rem !important; min-width:0 !important; }
.st-key-so_wrap [class*="st-key-tools_"] [data-testid="stPopover"] button div[aria-hidden="true"] { display:none !important; }
</style>"""

_FLAME = ("<svg viewBox='0 0 24 24' fill='%s' stroke='none'><path d='M12 2c1 4 5 5 5 10a5 5 0 0 1-10 0c0-2 1-3 2-4 0 2 1 3 2 3 0-4-1-6 1-9z'/></svg>")


def _badge_svg(path: str) -> str:
    return f"<svg viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2.2' stroke-linecap='round' stroke-linejoin='round'>{path}</svg>"


def _lv_name(lv: int) -> str:
    return TN(f"n_cp_lv{min(max(lv, 1), 8)}")


def level_pill(user: str) -> str:
    try:
        return f'<span class="vsx-lv" title="{_E(_lv_name(cp.level_of_user(user)))}">{_E(TN("n_cp_lvl_short", n=cp.level_of_user(user)))}</span>'
    except Exception:
        return ""


def badges_html(user: str, all_: bool = False, limit: int = 6) -> str:
    g = cp.profile_gami(user)
    out = []
    for bid, path, col, _need in cp.BADGES:
        have = bid in g["badges"]
        if not have and not all_:
            continue
        out.append(f'<span class="vsx-bdg{"" if have else " lock"}" title="{_E(TN("n_cp_bdd_" + bid), True)}">'
                   f'<span class="ic" style="background:{col}">{_badge_svg(path)}</span>{_E(TN("n_cp_bd_" + bid))}</span>')
        if not all_ and len(out) >= limit:
            break
    return f'<div class="vsx-bdgs">{"".join(out)}</div>' if out else ""


def gami_card(user: str, full: bool = False) -> None:
    """Série de jours, niveau + barre d'XP, badges. `full` : tous les badges (verrouillés en gris)."""
    g = cp.profile_gami(user)
    pct = 100 if not g["need"] else int(100 * g["cur"] / max(g["need"], 1))
    nxt = TN("n_cp_xp_max") if not g["need"] else TN("n_cp_xp_next", cur=g["cur"], need=g["need"])
    flame = _FLAME % ("#F59E0B" if g["streak"] else "#94A3B8")
    hint = "" if g["active_today"] or not g["streak"] else f'<div class="vsx-page-sub" style="margin-top:.35rem">{_E(TN("n_cp_streak_keep"))}</div>'
    bd = badges_html(user, all_=full)
    st.markdown(
        f'<div class="vsx-gami"><div class="vsx-flame{"" if g["streak"] else " off"}">{flame}<b>{g["streak"]}</b><small>{_E(TN("n_cp_days"))}</small></div>'
        f'<div class="vsx-lvl"><span class="n">{_E(TN("n_cp_lvl", n=g["level"], name=_lv_name(g["level"])))}</span><span class="x">{g["xp"]} XP</span>'
        f'<div class="vsx-bar"><i style="width:{pct}%"></i></div><div class="vsx-page-sub" style="margin-top:.3rem">{_E(nxt)}</div>{hint}</div></div>'
        + (f'<div style="margin:-.3rem 0 .9rem">{bd}</div>' if bd else ""), unsafe_allow_html=True)


# ───────────────────────── Pour toi + tendances ─────────────────────────
def render_for_you(user: str, tier: int, post_card) -> None:
    mine = cp.followed_tags(user)
    limit = cp.TAG_FOLLOW_LIMIT.get(tier, 3)
    st.markdown(f"**{_E(TN('n_cp_trending'))}**")
    tr = [(t, n) for t, n in cp.trending(8) if t not in mine]
    if tr:
        with st.container(horizontal=True, key="tg_row"):
            for t, n in tr:
                if st.button(f"#{t} · {n}", key=f"tg_{t}", type="secondary", icon=":material/add:"):
                    ok, code = cp.follow_tag(user, t, tier)
                    st.toast(TN("n_cp_followed", tag=t) if ok else TN("n_cp_follow_limit", n=limit))
                    st.rerun()
    else:
        st.caption(TN("n_cp_no_trend"))
    if mine:
        st.markdown(f"**{_E(TN('n_cp_my_topics', n=len(mine), max=limit))}**")
        with st.container(horizontal=True, key="utg_row"):
            for t in mine:
                if st.button(f"#{t}", key=f"utg_{t}", type="primary", icon=":material/close:", help=TN("n_cp_unfollow")):
                    cp.unfollow_tag(user, t)
                    st.rerun()
    else:
        st.caption(TN("n_cp_topics_hint"))
    posts = cp.for_you(user)
    if not posts:
        st.info(TN("n_cp_foryou_empty"))
        return
    for p in posts:
        post_card(p, user, "y")


# ───────────────────────── Groupes d'étude ─────────────────────────
def _group_err(code: str, tier: int) -> str:
    return {"name": TN("n_cp_g_err_name"), "exists": TN("n_cp_g_err_exists"),
            "limit_create": TN("n_cp_g_err_create", n=cp.GROUP_CREATE.get(tier, 0)),
            "limit_join": TN("n_cp_g_err_join", n=cp.GROUP_JOIN.get(tier, 2)), "gone": TN("n_cp_g_err_gone")}.get(code, code)


def _group_row(g: dict, user: str, tier: int, joined: bool) -> None:
    a, b = st.columns([5, 2], vertical_alignment="center")
    a.markdown(f'<div class="vsx-grpcard"><b>{_E(g["name"])}</b> <span>· {_E(TN("n_cp_g_members", n=len(g["members"])))}</span>'
               + (f'<br><span>{_E(g["desc"])}</span>' if g.get("desc") else "") + "</div>", unsafe_allow_html=True)
    if joined:
        if b.button(TN("n_cp_g_open"), key=f"go_{g['id']}", icon=":material/arrow_forward:"):
            st.session_state["so_group"] = g["id"]
            st.rerun()
    elif b.button(TN("n_cp_g_join"), key=f"gj_{g['id']}", type="primary", icon=":material/group_add:"):
        ok, code = cp.join_group(user, tier, g["id"])
        if ok:
            st.session_state["so_group"] = g["id"]
            st.rerun()
        st.warning(_group_err(code, tier))


def render_groups(user: str, tier: int, post_card) -> None:
    gid = st.session_state.get("so_group")
    _g = cp.get_group(gid) if gid else None
    if gid and _g and user in _g["members"]:
        _group_view(user, tier, gid, post_card)
        return
    st.session_state.pop("so_group", None)
    mine = cp.my_groups(user)
    st.caption(TN("n_cp_g_quota", used=len(mine), n=cp.GROUP_JOIN.get(tier, 2), c=cp.created_count(user), cmax=cp.GROUP_CREATE.get(tier, 0)))
    st.markdown(f"**{_E(TN('n_cp_g_mine'))}**")
    if not mine:
        st.caption(TN("n_cp_g_none"))
    for g in mine:
        _group_row(g, user, tier, True)
    with st.expander(TN("n_cp_g_create"), icon=":material/add_circle:"):
        if cp.GROUP_CREATE.get(tier, 0) <= 0:
            st.info(TN("n_cp_g_locked"))
        else:
            with st.form("g_new", border=False, clear_on_submit=True):
                nm = st.text_input(TN("n_cp_g_name"), max_chars=40, placeholder=TN("n_cp_g_name_ph"))
                ds = st.text_input(TN("n_cp_g_desc"), max_chars=160)
                if st.form_submit_button(TN("n_cp_g_create_btn"), type="primary", icon=":material/check:"):
                    ok, res = cp.create_group(user, tier, nm, ds)
                    if ok:
                        st.session_state["so_group"] = res
                        st.rerun()
                    st.warning(_group_err(res, tier))
    st.markdown(f"**{_E(TN('n_cp_g_discover'))}**")
    q = st.text_input(TN("n_cp_g_search"), key="g_q", label_visibility="collapsed", placeholder=TN("n_cp_g_search"))
    found = cp.discover_groups(user, q)
    if not found:
        st.caption(TN("n_cp_g_nofound"))
    for g in found:
        _group_row(g, user, tier, False)


def _group_view(user: str, tier: int, gid: str, post_card) -> None:
    g = cp.get_group(gid) or {}
    if not g:
        st.session_state.pop("so_group", None)
        return
    if st.button(TN("n_pf_back"), key="g_back", type="tertiary", icon=":material/arrow_back:"):
        st.session_state.pop("so_group", None)
        st.rerun()
    st.markdown(f'<div class="vsx-pname" style="margin:.2rem 0">{_E(g["name"])}</div>'
                f'<div class="vsx-page-sub">{_E(g.get("desc", ""))} · {_E(TN("n_cp_g_members", n=len(g["members"])))} · {_E(TN("n_cp_g_owner", name=g["owner"]))}</div>',
                unsafe_allow_html=True)
    c1, c2 = st.columns([3, 2])
    if g["owner"] != user:
        if c2.button(TN("n_cp_g_leave"), key="g_leave", icon=":material/logout:"):
            cp.leave_group(user, gid)
            st.session_state.pop("so_group", None)
            st.rerun()
    else:
        if c2.checkbox(TN("n_cp_g_del_ask"), key="g_del_ck") and c2.button(TN("n_cp_g_del"), key="g_del", type="primary", icon=":material/delete:"):
            cp.delete_group(user, gid)
            st.session_state.pop("so_group", None)
            st.rerun()
    t1, t2, t3 = st.tabs([TN("n_cp_g_tab_posts"), TN("n_cp_g_tab_challenge"), TN("n_cp_g_tab_members")])
    with t1:
        st.caption(TN("n_cp_g_share_hint"))
        ps = cp.group_posts(gid)
        if not ps:
            st.info(TN("n_cp_g_noposts"))
        for p in ps:
            post_card(p, user, "g")
    with t2:
        _challenge(user, tier, gid)
    with t3:
        for u in g["members"]:
            a, b = st.columns([6, 2], vertical_alignment="center")
            a.markdown(f"**{_E(u)}**" + (f" · {_E(TN('n_cp_g_admin'))}" if u == g["owner"] else ""))
            if b.button(TN("n_pf_open"), key=f"gm_{u}", type="tertiary", icon=":material/account_circle:"):
                st.session_state["so_profile"] = u
                st.rerun()


def _challenge(user: str, tier: int, gid: str) -> None:
    ch = cp.challenge_of(gid)
    st.caption(TN("n_cp_ch_hint"))
    if not ch:
        if st.button(TN("n_cp_ch_start"), key="ch_gen", type="primary", icon=":material/quiz:"):
            with st.spinner(TN("n_cp_ch_gen")):
                ok, code = cp.generate_challenge(user, gid, TN("n_mx_lang"))
            if ok:
                st.rerun()
            st.warning(TN("n_cp_ch_few") if code == "few_posts" else TN("n_cp_ch_fail"))
        return
    scores = ch.get("scores", {})
    if user in scores:
        s = scores[user]
        st.success(TN("n_cp_ch_done", s=s["score"], t=s["total"]))
    else:
        with st.form(f"ch_form_{gid}", border=False):
            ans = []
            for i, q in enumerate(ch["questions"]):
                ans.append(st.radio(f"{i + 1}. {q['q']}", range(4), format_func=lambda j, o=q["options"]: o[j], index=None, key=f"chq_{gid}_{i}"))
            if st.form_submit_button(TN("n_cp_ch_submit"), type="primary", icon=":material/check:"):
                if any(a is None for a in ans):
                    st.warning(TN("n_cp_ch_all"))
                else:
                    cp.submit_challenge(user, gid, ans)
                    st.rerun()
    st.markdown(f"**{_E(TN('n_cp_ch_board'))}**")
    rows = cp.leaderboard(gid)
    if not rows:
        st.caption(TN("n_cp_ch_noscore"))
    for i, (u, s, t) in enumerate(rows, 1):
        st.markdown(f"{i}. **{_E(u)}** — {s}/{t}")


# ───────────────────────── Outils d'un résumé ─────────────────────────
def reactions_line(p: dict, user: str) -> str:
    r = cp.reacts(p)
    chips = [f'<span class="{"on" if user in r[k] else ""}">{_E(TN("n_cp_rx_" + k))} {len(r[k])}</span>' for k in cp.REACTIONS if r[k]]
    return f'<div class="vsx-rx">{"".join(chips)}</div>' if chips else ""


def post_tools(p: dict, user: str, tier: int, k: str) -> None:
    """Deux menus compacts dans la barre d'actions : réactions, et outils d'étude (réviser / question IA / remixer)."""
    pid = p["id"]
    r = cp.reacts(p)
    with st.popover(" ", icon=":material/add_reaction:", type="tertiary", help=TN("n_cp_react")):
        for kind in cp.REACTIONS:
            mark = ":material/check:" if user in r[kind] else None
            if st.button(f"{TN('n_cp_rx_' + kind)}  ·  {len(r[kind])}", key=f"rx_{kind}_{k}", icon=mark, use_container_width=True):
                cp.react(user, pid, kind)
                st.rerun()
    with st.popover(" ", icon=":material/school:", type="tertiary", help=TN("n_cp_study")):
        st.caption(TN("n_cp_study_sub"))
        # 1) flashcards
        if p["author"] != user or True:
            locked = tier < 1
            if st.button(TN("n_cp_to_cards") + (f"  ({TN('n_cp_plan_basic')})" if locked else ""), key=f"tc_{k}", icon=":material/style:",
                         use_container_width=True, disabled=locked):
                with st.spinner(TN("n_cp_cards_gen")):
                    ok, res = cp.cards_from_post(user, tier, p, TN("n_mx_lang"))
                if ok:
                    st.session_state["page"] = "revision"
                    st.toast(TN("n_cp_cards_ok", n=res))
                    st.rerun()
                st.warning(TN("n_cp_cards_fail"))
        # 2) question à l'IA (Premium+)
        with st.form(f"ai_{k}", border=False):
            q = st.text_input(TN("n_cp_ask"), key=f"aiq_{k}", max_chars=400, placeholder=TN("n_cp_ask_ph"), disabled=tier < 3)
            go = st.form_submit_button(TN("n_cp_ask_btn") + ("" if tier >= 3 else f"  ({TN('n_cp_plan_plus')})"), icon=":material/auto_awesome:",
                                       disabled=tier < 3, use_container_width=True)
            if go and q.strip():
                with st.spinner(TN("n_cp_ask_wait")):
                    ok, res = cp.ask_post(user, tier, p, q, TN("n_mx_lang"))
                if ok:
                    st.session_state[f"ai_ans_{k}"] = res
                else:
                    st.warning({"limit": TN("n_cp_ask_limit", n=cp.AI_QUESTIONS_PER_DAY)}.get(res, TN("n_cp_ask_fail")))
        if st.session_state.get(f"ai_ans_{k}"):
            st.markdown(f'<div class="vsx-note">{_E(st.session_state[f"ai_ans_{k}"])}</div>', unsafe_allow_html=True)
            st.caption(TN("n_cp_ask_left", n=cp.ai_left(user)))
        # 3) remix
        if p["author"] != user:
            with st.form(f"rmx_{k}", border=False, clear_on_submit=True):
                add = st.text_area(TN("n_cp_remix"), key=f"rmxt_{k}", max_chars=300, height=70, placeholder=TN("n_cp_remix_ph"))
                if st.form_submit_button(TN("n_cp_remix_btn"), icon=":material/fork_right:", use_container_width=True):
                    ok, code = so.remix_post(user, tier, pid, add)
                    if ok:
                        st.toast(TN("n_cp_remix_ok"))
                        st.rerun()
                    st.warning(TN("n_so_limit", n=so.SHARE_LIMIT_FREE) if code == "limit" else TN("n_cp_remix_fail"))