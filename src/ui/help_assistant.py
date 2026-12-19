"""
Assistant d'aide (Groq) : explique n'importe quelle section de l'application, dans la langue de l'utilisateur.
Il répond uniquement d'après help_guide.GUIDE ; si l'IA est indisponible, il affiche les sections les plus proches.

    from src.ui.help_assistant import render_help_page, render_help_hint
    render_help_page(user, tier)          # page « Aide »
    render_help_hint("revision")          # petit bloc « Besoin d'aide ? » en haut d'une page
"""

import streamlit as st

from src.help_guide import get_guide, sections_text, search, log_gap, gaps, clear_gap, auto_guide, custom_sections  # type: ignore[import-not-found]
from src.ui.i18n_new import TN  # type: ignore[import-not-found]
from src.ui.llm_tools import ask_text  # type: ignore[import-not-found]
from src.ui.widget_fix import apply_widget_fix  # type: ignore[import-not-found]

MAX_PER_SESSION = 30
_PLAN = {0: "Gratuit", 1: "Basique", 2: "Premium", 3: "Premium+"}

_SYS = (
    "Tu es l'assistant d'aide de VideoScribe AI. Tu aides l'utilisateur à comprendre l'application. Réponds en @LANG@, de façon claire, chaleureuse et courte "
    "(3 à 8 lignes ; étapes numérotées si c'est une procédure). Appuie-toi UNIQUEMENT sur le guide ci-dessous. N'invente aucune fonction, aucun chiffre ni aucun prix : "
    "si l'information n'est pas dans le guide, dis-le et renvoie vers la page Contact. Si une fonction demande une formule supérieure à celle de l'utilisateur, "
    "explique-le simplement et propose la page Premium. Mentionne le nom exact de la page ou du bouton à utiliser.\n"
    "Formule de l'utilisateur : @PLAN@. Page où il se trouve : @PAGE@.\n\nGUIDE :\n@GUIDE@"
)


def _answer(q: str, hist: list, tier: int, page: str):
    G = get_guide()
    sys = (_SYS.replace("@LANG@", TN("n_mx_lang")).replace("@PLAN@", _PLAN.get(tier, "Gratuit"))
           .replace("@PAGE@", page or "?").replace("@GUIDE@", sections_text(G)))
    ans = ask_text(sys, hist[-8:] + [{"role": "user", "content": q}], max_tokens=700)
    if ans:
        return ans, False
    keys = search(q, guide=G)
    if not keys:
        log_gap(q)                     # question sans réponse : remonte dans l'onglet admin « Aide »
        return TN("n_hp_nofound"), True
    return "\n\n".join(f"**{G[k]['title']}**\n{G[k]['text']}" for k in keys), True


def _go(page: str, frm: str = ""):
    st.session_state.page = page
    if frm:
        st.session_state["hp_from"] = frm


def render_help_page(user: str, tier: int = 0) -> None:
    apply_widget_fix()
    S = st.session_state
    # Mobile : la barre de saisie (fixe en bas) passait sous la barre de navigation → on la remonte au-dessus
    st.markdown("""<style>@media (max-width:768px){
      html body .stApp [data-testid="stBottom"] { padding-bottom:calc(88px + env(safe-area-inset-bottom)) !important; background:transparent !important; z-index:999990 !important; }
      html body .stApp [data-testid="stBottom"] > div { background:transparent !important; }
    }</style>""", unsafe_allow_html=True)
    st.markdown("## 💡 " + TN("n_hp_title"))
    st.caption(TN("n_hp_sub"))
    hist = S.setdefault("hp_hist", [])
    asked = S.get("hp_count", 0)
    cur = S.get("hp_from", "")

    pending = None
    if not hist:
        st.markdown("#### " + TN("n_hp_try"))
        chips = [TN(f"n_hp_q{i}") for i in range(1, 5)]
        cols = st.columns(2)
        for i, c in enumerate(chips):
            if cols[i % 2].button(c, key=f"hp_chip{i}", use_container_width=True):
                pending = c
    for m in hist:
        with st.chat_message(m["role"]):
            st.markdown(m["content"])

    q = st.chat_input(TN("n_hp_ph"), key="hp_input")
    q = q or pending
    if q:
        if asked >= MAX_PER_SESSION:
            st.warning(TN("n_hp_limit"))
        else:
            S["hp_count"] = asked + 1
            hist.append({"role": "user", "content": q[:500]})
            with st.spinner(TN("n_hp_busy")):
                ans, fb = _answer(q[:500], hist[:-1], tier, cur)
            hist.append({"role": "assistant", "content": ans})
            st.rerun()
    if hist:
        c1, c2 = st.columns(2)
        if c1.button(TN("n_hp_clear"), key="hp_clear", use_container_width=True):
            S["hp_hist"] = []
            st.rerun()
        c2.button(TN("n_hp_contact"), key="hp_contact", use_container_width=True, on_click=_go, args=("contact",))


def render_help_hint(section: str) -> None:
    """Bloc repliable « Besoin d'aide ? » : explication de la section + lien vers l'assistant."""
    g = get_guide().get(section)
    if not g:
        return
    with st.expander(TN("n_hp_hint"), icon=":material/help:"):
        if st.session_state.get("cfg_lang", "fr") == "fr":      # le guide est rédigé en français
            st.markdown(g["text"])
        st.button(TN("n_hp_ask"), key=f"hp_hint_{section}", on_click=_go, args=("aide", section))


# ───────────── admin : sections, questions sans réponse ─────────────
def render_help_admin() -> None:
    from src import docstore  # type: ignore[import-not-found]
    st.markdown("#### 💡 " + TN("n_hp_adm_title"))
    st.caption(TN("n_hp_adm_sub"))
    cust = custom_sections()

    # 1. questions sans réponse
    gp = gaps()
    st.markdown("##### " + TN("n_hp_adm_gaps", n=len(gp)))
    if not gp:
        st.caption(TN("n_hp_adm_nogaps"))
    for gid, d in gp[:15]:
        a, b, c = st.columns([6, 1.3, 1])
        a.markdown(f"**{d['q']}**  \n<small>×{d['count']} · {d.get('last', '')[:10]}</small>", unsafe_allow_html=True)
        if b.button(TN("n_hp_adm_use"), key=f"hpg_use_{gid}", use_container_width=True):
            st.session_state["hpa_title"] = d["q"][:60]
            st.session_state["hpa_key"] = ""
            st.session_state["hpa_text"] = ""
        if c.button("✕", key=f"hpg_x_{gid}"):
            clear_gap(gid)
            st.rerun()

    # 2. ajouter / remplacer une section
    st.markdown("##### " + TN("n_hp_adm_edit"))
    auto = auto_guide()
    with st.form("hpa_form", clear_on_submit=False):
        k = st.text_input(TN("n_hp_adm_key"), key="hpa_key", help=TN("n_hp_adm_key_help"))
        t = st.text_input(TN("n_hp_adm_titlef"), key="hpa_title")
        kw = st.text_input(TN("n_hp_adm_kw"), key="hpa_kw")
        tx = st.text_area(TN("n_hp_adm_text"), key="hpa_text", height=140)
        if st.form_submit_button(TN("n_hp_adm_save"), type="primary", use_container_width=True):
            kk = "".join(ch for ch in k.strip().lower().replace(" ", "_") if ch.isalnum() or ch == "_")[:40]
            if kk and tx.strip():
                docstore.put("help_custom", kk, {"title": t.strip() or kk, "kw": kw.strip(), "text": tx.strip(), "page": "", "hidden": False})
                st.success(TN("n_hp_adm_saved"))
                st.rerun()
            else:
                st.warning(TN("n_hp_adm_need"))

    # 3. état actuel
    st.markdown("##### " + TN("n_hp_adm_current"))
    for key, v in get_guide().items():
        is_cust = key in cust and not cust[key].get("hidden")
        with st.expander(f"{'✏️' if is_cust else '⚙️'} {v['title']}  ·  `{key}`"):
            st.markdown(v["text"])
            st.caption(TN("n_hp_adm_custom") if is_cust else TN("n_hp_adm_auto"))
            if is_cust and st.button(TN("n_hp_adm_del") if key not in auto else TN("n_hp_adm_restore"), key=f"hpd_{key}"):
                docstore.delete("help_custom", key)
                st.rerun()
            if (not is_cust) and key in auto and st.button(TN("n_hp_adm_hide"), key=f"hph_{key}"):
                docstore.put("help_custom", key, {"hidden": True})
                st.rerun()
    hidden = [k for k, c in cust.items() if c.get("hidden")]
    for key in hidden:
        if st.button(TN("n_hp_adm_unhide", name=key), key=f"hpu_{key}"):
            docstore.delete("help_custom", key)
            st.rerun()