"""
Page « Historique » — refonte façon application mobile (cartes arrondies, pastilles de filtre, état vide soigné).

Remplace la fonction `render_historique()` de app.py. Dans app.py :

    from src.pages.history import render_historique as render_historique_v2
    ...
    if page == "historique" and not is_guest: render_historique_v2(user, tier); st.stop()
"""

import html as _html
from datetime import datetime, timedelta

import streamlit as st

from src.ui.i18n import T
from src.ui.i18n_new import TN  # type: ignore[import-not-found]
from src.ui.layout import render_footer
from src.ui.mobile import theme_tokens
from src.ui.widget_fix import apply_widget_fix  # type: ignore[import-not-found]
from src.ui.fast import get_history, clear_history
from src.ui.fast import load_favs, toggle_fav

_CSS = """
html body .stApp .vh-w { white-space:normal; }
html body .stApp .vh-w * { box-sizing:border-box; }
html body .stApp .vh-title { font-family:'Sora',sans-serif; font-weight:800; font-size:clamp(1.6rem,5.5vw,2.3rem); letter-spacing:-.03em; line-height:1.1; color:@ink@ !important; margin:.2rem 0 0; }
html body .stApp .vh-sub { color:@soft@ !important; font-size:.92rem; margin:.3rem 0 0; }

/* En-tête : titre à gauche, bouton à droite — sur toutes les largeurs */
html body .stApp div[data-testid="stVerticalBlock"].st-key-vh_head [data-testid="stHorizontalBlock"] { display:grid !important; grid-template-columns:minmax(0,1fr) auto !important; gap:12px !important; align-items:center !important; flex-direction:row !important; }
html body .stApp div[data-testid="stVerticalBlock"].st-key-vh_head [data-testid="stColumn"] { width:auto !important; min-width:0 !important; flex:none !important; }
html body .stApp .st-key-vh_new button { height:48px !important; padding:0 18px !important; border-radius:16px !important; font-weight:800 !important; white-space:nowrap !important;
  background:linear-gradient(135deg,@acc@,@acc_dark@) !important; border:none !important; box-shadow:0 12px 26px rgba(30,100,200,.32) !important; }
html body .stApp .st-key-vh_new button p { color:#fff !important; font-weight:800 !important; }

/* Cartes chiffres */
html body .stApp .vh-kpis { display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:clamp(.5rem,2vw,1rem); margin:1.1rem 0 1.2rem; }
html body .stApp .vh-kpi { background:@surface@; border:1px solid @line@; border-radius:22px; padding:clamp(.8rem,3vw,1.2rem); box-shadow:@shadow@; min-height:104px; }
html body .stApp .vh-kpi small { display:block; color:@soft@ !important; font-size:clamp(.72rem,2.6vw,.9rem); line-height:1.25; min-height:2.5em; }
html body .stApp .vh-kpi b { display:block; margin-top:.3rem; font-family:'Sora',sans-serif; font-weight:800; font-size:clamp(1.7rem,7vw,2.4rem); color:@ink@ !important; letter-spacing:-.03em; }

/* Pastilles de filtre */
.stApp .st-key-vh_pills { margin:0 0 1rem; }
.stApp .st-key-vh_pills [role="radiogroup"] { gap:.5rem; flex-wrap:wrap; }
.stApp .st-key-vh_pills [data-testid="stRadioOption"], .stApp .st-key-vh_pills label[data-baseweb="radio"] { padding:.55rem 1.25rem; margin:0; border-radius:999px; background:@surface@; border:1px solid @line@; cursor:pointer; transition:all .2s ease; }
.stApp .st-key-vh_pills [data-testid="stRadioOption"] > div > div:first-child, .stApp .st-key-vh_pills label[data-baseweb="radio"] > div:first-child { display:none !important; }
.stApp .st-key-vh_pills [data-testid="stRadioOption"] p, .stApp .st-key-vh_pills label[data-baseweb="radio"] p { font-weight:700 !important; font-size:.95rem !important; margin:0 !important; color:@soft@ !important; }
.stApp .st-key-vh_pills [data-testid="stRadioOption"][data-selected="true"], .stApp .st-key-vh_pills label[data-baseweb="radio"]:has(input:checked) { background:linear-gradient(135deg,@acc@,@acc_dark@); border-color:transparent; box-shadow:0 10px 22px rgba(30,100,200,.28); }
.stApp .st-key-vh_pills [data-testid="stRadioOption"][data-selected="true"] p, .stApp .st-key-vh_pills label[data-baseweb="radio"]:has(input:checked) p { color:#fff !important; }

/* Cartes d'analyse */
html body .stApp .vh-card { display:flex; align-items:center; gap:14px; background:@surface@; border:1px solid @line@; border-radius:22px; padding:12px; box-shadow:@shadow@; transition:transform .35s cubic-bezier(.16,1,.3,1), box-shadow .3s ease; }
html body .stApp .vh-card:hover { transform:translateY(-3px); }
html body .stApp .vh-thumb { position:relative; flex:none; width:92px; height:64px; border-radius:14px; overflow:hidden; background:linear-gradient(135deg,@acc_dark@,@acc@); display:flex; align-items:center; justify-content:center; color:#fff; font-weight:800; }
html body .stApp .vh-thumb img { position:absolute; inset:0; width:100%; height:100%; object-fit:cover; }
html body .stApp .vh-meta { min-width:0; flex:1; }
html body .stApp .vh-meta b { display:block; color:@ink@ !important; font-size:.98rem; line-height:1.3; display:-webkit-box; -webkit-line-clamp:2; -webkit-box-orient:vertical; overflow:hidden; }
html body .stApp .vh-meta small { display:block; margin-top:.3rem; color:@soft@ !important; font-size:.78rem; }
html body .stApp .vh-star { flex:none; font-size:1.1rem; }
html body div[data-testid="stVerticalBlock"][class*="st-key-hc_"] { margin:.35rem 0 1rem; }
html body div[data-testid="stVerticalBlock"][class*="st-key-hc_"] [data-testid="stHorizontalBlock"] { display:grid !important; grid-template-columns:minmax(0,1fr) 56px !important; gap:8px !important; flex-direction:row !important; }
html body div[data-testid="stVerticalBlock"][class*="st-key-hc_"] [data-testid="stColumn"] { width:auto !important; min-width:0 !important; flex:none !important; }
html body .stApp [class*="st-key-hc_"] button { border-radius:14px !important; min-height:44px !important; }
html body .stApp [class*="st-key-hc_"] button[data-testid="stBaseButton-secondary"] { background:@surface@ !important; border:1px solid @line@ !important; }
html body .stApp [class*="st-key-hc_"] button[data-testid="stBaseButton-secondary"] p { color:@ink@ !important; }

/* Menu ⋮ : fond et texte suivent le thème (clair / sombre) */
html body [data-testid="stPopoverBody"]:has([class*="st-key-hfav_"]) { background:@pop@ !important; border:1px solid @popline@ !important; border-radius:18px !important; box-shadow:0 18px 40px rgba(0,0,0,.22) !important; padding:.4rem !important; }
html body [data-testid="stPopoverBody"] [class*="st-key-hfav_"] button, html body [data-testid="stPopoverBody"] [class*="st-key-hdel_"] button, html body [data-testid="stPopoverBody"] a[data-testid="stBaseLinkButton-secondary"] { background:transparent !important; border:0 !important; color:@ink@ !important; }
html body [data-testid="stPopoverBody"] [class*="st-key-hfav_"] button:hover, html body [data-testid="stPopoverBody"] a[data-testid="stBaseLinkButton-secondary"]:hover { background:@pophov@ !important; }
html body [data-testid="stPopoverBody"] [class*="st-key-hfav_"] button p, html body [data-testid="stPopoverBody"] [class*="st-key-hfav_"] button span, html body [data-testid="stPopoverBody"] a[data-testid="stBaseLinkButton-secondary"] p, html body [data-testid="stPopoverBody"] a[data-testid="stBaseLinkButton-secondary"] span { color:@ink@ !important; opacity:1 !important; }
html body [data-testid="stPopoverBody"] [class*="st-key-hdel_"] button p, html body [data-testid="stPopoverBody"] [class*="st-key-hdel_"] button span { color:#EF4444 !important; }
/* Menu ⋮ */
html body .stApp [class*="st-key-hc_"] [data-testid="stPopover"] button { font-size:1.35rem !important; font-weight:900 !important; letter-spacing:0; }
html body .stApp [class*="st-key-hc_"] [data-testid="stPopover"] button [data-testid="stIconMaterial"], html body .stApp [class*="st-key-hc_"] [data-testid="stPopover"] button svg { display:none !important; }
html body .stApp [class*="st-key-hc_"] [data-testid="stPopover"] button p { color:@ink@ !important; margin:0 !important; line-height:1; }
html body [data-testid="stPopoverBody"] [class*="st-key-hfav_"] button, html body [data-testid="stPopoverBody"] [class*="st-key-hdel_"] button, html body [data-testid="stPopoverBody"] a[data-testid="stBaseLinkButton-secondary"] {
  justify-content:flex-start !important; border:0 !important; background:transparent !important; box-shadow:none !important; border-radius:12px !important; min-height:44px !important; transition:background .2s ease, transform .2s ease; }
html body [data-testid="stPopoverBody"] [class*="st-key-hfav_"] button:hover, html body [data-testid="stPopoverBody"] a[data-testid="stBaseLinkButton-secondary"]:hover { background:rgba(128,128,128,.14) !important; transform:translateX(3px); }
html body [data-testid="stPopoverBody"] [class*="st-key-hfav_"] button > div, html body [data-testid="stPopoverBody"] [class*="st-key-hdel_"] button > div, html body [data-testid="stPopoverBody"] a[data-testid="stBaseLinkButton-secondary"] > div { justify-content:flex-start !important; width:100%; text-align:left !important; }
html body [data-testid="stPopoverBody"] [class*="st-key-hfav_"] button p, html body [data-testid="stPopoverBody"] a[data-testid="stBaseLinkButton-secondary"] p { color:@ink@ !important; text-align:left !important; font-weight:700 !important; }
html body .stApp [class*="st-key-hc_"] [data-testid="stPopover"] > div > button, html body .stApp [class*="st-key-hc_"] [data-testid="stPopover"] button[data-testid="stPopoverButton"] { background:@surface@ !important; border:1px solid @line@ !important; }
html body [data-testid="stPopoverBody"] [class*="st-key-hdel_"] button p { color:#EF4444 !important; font-weight:700 !important; }
html body [data-testid="stPopoverBody"] [class*="st-key-hdel_"] button:hover { background:rgba(239,68,68,.14) !important; transform:translateX(3px); }
html body .stApp .vh-ask { margin:-.5rem 0 .5rem; padding:.7rem 1rem; border-radius:16px; font-weight:700; font-size:.9rem; color:#EF4444 !important; background:rgba(239,68,68,.10); border:1px solid rgba(239,68,68,.35); }
html body div[data-testid="stVerticalBlock"][class*="st-key-hq_"] { margin:0 0 1rem; }
html body .stApp [class*="st-key-hq_"] button[data-testid="stBaseButton-primary"] { background:#EF4444 !important; border:0 !important; box-shadow:0 10px 22px rgba(239,68,68,.3) !important; }
html body .stApp [class*="st-key-hq_"] button[data-testid="stBaseButton-primary"] p { color:#fff !important; font-weight:800 !important; }

/* État vide */
html body .stApp .vh-empty { text-align:center; background:@surface@; border:1px solid @line@; border-radius:28px; padding:clamp(1.6rem,6vw,3rem) 1.2rem 1.4rem; box-shadow:@shadow@; margin-top:.4rem; }
html body .stApp .vh-empty .ic { width:84px; height:84px; margin:0 auto 1.1rem; border-radius:50%; background:@surface2@; display:flex; align-items:center; justify-content:center; color:@acc@; }
html body .stApp .vh-empty h3 { font-family:'Sora',sans-serif; font-weight:800; font-size:1.35rem; color:@ink@ !important; margin:0 0 .4rem; padding:0; }
html body .stApp .vh-empty p { color:@soft@ !important; font-size:1rem; line-height:1.6; margin:0 auto .4rem; max-width:340px; }
.stApp .st-key-vh_empty_cta { margin-top:.2rem; }
.stApp .st-key-vh_empty_cta button { height:56px !important; border-radius:18px !important; font-weight:800 !important; background:linear-gradient(135deg,@acc@,@acc_dark@) !important; border:none !important; box-shadow:0 14px 28px rgba(30,100,200,.32) !important; }
.stApp .st-key-vh_empty_cta button p { color:#fff !important; font-weight:800 !important; font-size:1.05rem !important; }
"""

_EMPTY_ICON = ('<svg width="38" height="38" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
               '<rect x="3" y="9" width="18" height="12" rx="2.5"/><path d="M3 9l2.2-5 4.2 1.2M9.4 5.2L13.6 6.4M13.6 6.4L17.8 7.6M7 9l-1-4M12 9l-1-3M17 9l-1-3"/></svg>')


def _md(html: str) -> None:
    st.markdown("\n".join(l.strip() for l in html.strip().splitlines() if l.strip()), unsafe_allow_html=True)


def _parse(h) -> datetime:
    try:
        return datetime.strptime(h["date"], "%d/%m/%Y %H:%M")
    except Exception:
        return datetime.min


def _supports_key() -> bool:
    import inspect
    try:
        return "key" in inspect.signature(st.popover).parameters
    except Exception:
        return False


def _keyed(key: str):
    try:
        return st.container(key=key)
    except TypeError:
        return st.container()


def _open(result) -> None:
    """Callback : ouvre l'analyse (ou une nouvelle) — une seule exécution du script."""
    st.session_state.result = result
    st.session_state.page = "analyse"


def _delete_one(user: str, h: dict) -> bool:
    """Supprime UNE analyse. Utilise la fonction native du gestionnaire si elle existe, sinon reconstruit l'historique sans elle."""
    from src import history_manager as _hm
    from src.ui import fast as _fast
    vid, date = h.get("video_id"), h.get("date")
    for name in ("delete_analysis", "delete_history_item", "remove_analysis", "delete_entry", "remove_entry"):
        fn = getattr(_hm, name, None)
        if callable(fn):
            for args in ((user, vid, date), (user, h), (user, vid)):
                try:
                    fn(*args)
                    _fast.clear()
                    return True
                except TypeError:
                    continue
                except Exception:
                    return False
    # repli : vider puis ré-enregistrer les autres analyses (de la plus ancienne à la plus récente)
    try:
        full = list(_hm.get_history(user) or [])
        rest = [x for x in full if not (x.get("video_id") == vid and x.get("date") == date)]
        if len(rest) == len(full):
            return False
        _hm.clear_history(user)
        try:
            for x in reversed(rest):
                _hm.save_analysis(user, x)
        except Exception:
            _hm.clear_history(user)
            for x in reversed(full):
                _hm.save_analysis(user, x)
            _fast.clear()
            return False
        _fast.clear()
        return True
    except Exception:
        return False


_FOLDER_LIMIT = {0: 0, 1: 3, 2: 10}  # Gratuit / Basique / Premium ; Premium+ (3) = illimité

def _none() -> str:
    return TN("n_none")


def _folder_limit(tier: int):
    return None if tier >= 3 else _FOLDER_LIMIT.get(tier, 0)


def _move(user: str, h: dict, folder: str) -> None:
    """Callback : range l'analyse dans un dossier (vide = retirer)."""
    from src import history_manager as _hm
    from src.ui import fast as _fast
    fn = getattr(_hm, "set_folder", None)
    ok = False
    if callable(fn):
        try:
            ok = bool(fn(user, h.get("video_id"), h.get("date"), folder))
        except Exception:
            ok = False
    try:
        _fast.clear()
    except Exception:
        pass
    st.toast(TN("n_moved_to", name=folder) if (ok and folder) else (TN("n_removed_from") if ok else TN("n_move_fail")))


def _on_pick(user: str, h: dict, key: str) -> None:
    v = st.session_state.get(key, _none())
    if v and v != _none():
        _move(user, h, v)
    else:
        _move(user, h, "")


def _on_new(user: str, h: dict, key: str, folders: list, tier: int) -> None:
    name = " ".join(str(st.session_state.get(key, "")).split())[:30]
    if not name:
        return
    lim = _folder_limit(tier)
    if name not in folders and lim is not None and len(folders) >= lim:
        st.toast(TN("n_folder_limit"))
        return
    st.session_state[key] = ""
    _move(user, h, name)


def _ask_delete(key: str) -> None:
    st.session_state["hist_del_ask"] = key


def _cancel_delete() -> None:
    st.session_state.pop("hist_del_ask", None)


def _confirm_delete(user: str, h: dict) -> None:
    ok = _delete_one(user, h)
    st.session_state.pop("hist_del_ask", None)
    if ok:
        vid = h.get("video_id")
        try:  # retire aussi le favori si plus aucune analyse de cette vidéo
            left = [x for x in (get_history(user) or []) if x.get("video_id") == vid and x is not h]
            if vid in set(load_favs(user) or []) and not left:
                toggle_fav(user, vid)
        except Exception:
            pass
        st.toast(TN("n_deleted"))
    else:
        st.toast(TN("n_delete_fail"))


def render_historique(user: str, tier: int) -> None:
    apply_widget_fix()
    t = theme_tokens()
    css = _CSS
    _dark = str(t.get("ink", "")).upper().startswith("#F")
    t = dict(t, pop="#0E1626" if _dark else "#FFFFFF", pophov="rgba(255,255,255,.08)" if _dark else "rgba(15,26,46,.06)",
             popline="rgba(255,255,255,.12)" if _dark else "rgba(15,26,46,.12)")
    for k, v in t.items():
        css = css.replace(f"@{k}@", v)
    style_tag = f"<style>{css}</style>"

    hist = get_history(user) or []
    favs = set(load_favs(user) or [])
    week_ago = datetime.now() - timedelta(days=7)
    n_week = sum(1 for h in hist if _parse(h) >= week_ago)

    # ── En-tête ──
    with _keyed("vh_head"):
        c1, c2 = st.columns([3, 2])
        with c1:
            _md(f'{style_tag}<div class="vh-w"><div class="vh-title">{_html.escape(T("hist_title"))}</div>'
                f'<div class="vh-sub">{_html.escape(T("hist_sub"))}</div></div>')
        with c2:
            with _keyed("vh_new"):
                st.button(f"＋ {T('m_analyse')}", key="hist_new", type="primary", on_click=_open, args=(None,))

    # ── Chiffres ──
    _md(f'''<div class="vh-w"><div class="vh-kpis">
      <div class="vh-kpi"><small>{_html.escape(T("total"))}</small><b>{len(hist)}</b></div>
      <div class="vh-kpi"><small>{_html.escape(T("this_week"))}</small><b>{n_week}</b></div>
      <div class="vh-kpi"><small>{_html.escape(T("favs"))}</small><b>{len(favs)}</b></div>
    </div></div>''')

    # ── Filtres ──
    opt_all, opt_fav, opt_week = TN("n_all"), T("favs"), T("this_week")
    with _keyed("vh_pills"):
        flt = st.radio(TN("n_filter"), [opt_all, opt_fav, opt_week], horizontal=True,
                       label_visibility="collapsed", key="hist_filter")

    q = ""
    if tier >= 2:
        q = st.text_input(T("search_ph"), placeholder=T("search_ph"), label_visibility="collapsed", key="hist_search").strip().lower()
    elif hist:
        _md(f'<div class="vh-w"><div class="vh-sub" style="margin:0 0 .8rem">🔒 {_html.escape(T("search_ph"))} — Premium</div></div>')
    if tier == 0 and len(hist) > 10:
        _md(f'<div class="vh-w"><div class="vh-sub" style="margin:0 0 .8rem">{_html.escape(T("plan_free"))} : 10 / {len(hist)}</div></div>')

    folders = sorted({h.get("folder") for h in hist if h.get("folder")})
    sel_folder = ""
    if tier >= 1 and folders:
        _all_f = TN("n_all_folders")
        pick = st.selectbox(TN("n_folder"), [_all_f] + folders, key="hist_folder_filter", label_visibility="collapsed")
        sel_folder = "" if pick == _all_f else pick

    shown = []
    for h in hist:
        if sel_folder and h.get("folder") != sel_folder: continue
        if flt == opt_fav and h.get("video_id") not in favs: continue
        if flt == opt_week and _parse(h) < week_ago: continue
        if q and q not in str(h).lower(): continue
        shown.append(h)

    # ── État vide ──
    if not shown:
        if hist:
            title, text = TN("n_no_result"), TN("n_no_result_txt")
        else:
            title, text = TN("n_empty"), TN("n_empty_txt")
        _md(f'<div class="vh-w"><div class="vh-empty"><div class="ic">{_EMPTY_ICON}</div><h3>{title}</h3><p>{text}</p></div></div>')
        with _keyed("vh_empty_cta"):
            if hist:
                st.button(TN("n_see_all"), key="hist_empty_cta", type="primary", use_container_width=True,
                          on_click=lambda: st.session_state.update(hist_filter=opt_all))
            else:
                st.button(TN("n_first"), key="hist_empty_cta", type="primary", use_container_width=True,
                          on_click=_open, args=(None,))
        render_footer(compact=True)
        return

    # ── Liste ──
    for i, h in enumerate(shown):
        vid = h.get("video_id", "")
        is_fav = vid in favs
        title = _html.escape(h.get("title") or f"Résumé — {vid}")
        meta = (f'{h.get("date","")} • {str(h.get("lang","")).upper()} • '
                f'{h.get("total_words",0):,} {T("words")} • {h.get("processing_time",0)} s'
                + (f' • 📁 {h["folder"]}' if h.get("folder") else ''))
        thumb = (f'<img src="https://i.ytimg.com/vi/{_html.escape(vid)}/mqdefault.jpg" alt="" loading="lazy">') if vid else ""
        _md(f'''<div class="vh-w"><div class="vh-card">
          <div class="vh-thumb">▶{thumb}</div>
          <div class="vh-meta"><b>{title}</b><small>{_html.escape(meta)}</small></div>
          <div class="vh-star">{"⭐" if is_fav else ""}</div>
        </div></div>''')
        key_id = f"{vid}|{h.get('date','')}"
        with _keyed(f"hc_{i}"):
            b1, b2 = st.columns([4, 1])
            with b1:
                st.button(T("open_analyse"), key=f"open_{vid}_{h.get('date','')}_{i}", use_container_width=True, on_click=_open, args=(h,))
            with b2:
                with st.popover("⋮", use_container_width=True, key=f"hmenu_{i}") if _supports_key() else st.popover("⋮", use_container_width=True):
                    st.button((("☆  " + TN("n_fav_del")) if is_fav else ("⭐  " + TN("n_fav_add"))), key=f"hfav_{i}", use_container_width=True,
                              on_click=toggle_fav, args=(user, vid))
                    if tier >= 1:
                        cur_f = h.get("folder") or _none()
                        opts = [_none()] + folders
                        kf = f"hfold_{i}"
                        st.selectbox("📁 " + TN("n_folder"), opts, index=opts.index(cur_f) if cur_f in opts else 0, key=kf,
                                     on_change=_on_pick, args=(user, h, kf))
                        kn = f"hnew_{i}"
                        st.text_input(TN("n_new_folder"), key=kn, placeholder=TN("n_folder_ph"), max_chars=30)
                        st.button("＋ " + TN("n_create_move"), key=f"hmk_{i}", use_container_width=True,
                                  on_click=_on_new, args=(user, h, kn, folders, tier))
                    else:
                        st.caption("🔒 " + TN("n_folders_locked"))
                    if vid:
                        st.link_button("▶  " + TN("n_yt"), f"https://www.youtube.com/watch?v={vid}", use_container_width=True)
                    st.button("🗑  " + TN("n_delete"), key=f"hdel_{i}", use_container_width=True, on_click=_ask_delete, args=(key_id,))
        if st.session_state.get("hist_del_ask") == key_id:
            _md(f'<div class="vh-w"><div class="vh-ask">{_html.escape(TN("n_confirm_del"))}</div></div>')
            with _keyed(f"hq_{i}"):
                q1, q2 = st.columns(2)
                with q1:
                    st.button(TN("n_cancel"), key=f"hno_{i}", use_container_width=True, on_click=_cancel_delete)
                with q2:
                    st.button(TN("n_yes_del"), key=f"hyes_{i}", use_container_width=True, type="primary", on_click=_confirm_delete, args=(user, h))

    st.markdown("---")
    st.button(T("clear_hist"), use_container_width=True, key="hist_clear", on_click=clear_history, args=(user,))
    render_footer(compact=True)