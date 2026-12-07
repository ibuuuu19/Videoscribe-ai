"""
Correctifs de couleurs des widgets Streamlit en mode CLAIR (listes déroulantes, boutons radio, bouton « Valider », score).
Le thème de base de Streamlit est sombre : sans ces règles, ces widgets restent noirs sur fond blanc en mode clair.

    from src.ui.widget_fix import apply_widget_fix
    apply_widget_fix()      # sans effet en mode sombre
"""

import streamlit as st

_CSS = """
<style>
html body .stApp [data-baseweb="select"] > div { background:#FFFFFF !important; border:1.5px solid rgba(15,26,46,.18) !important; color:#0F1A2E !important; }
html body .stApp [data-baseweb="select"] div, html body .stApp [data-baseweb="select"] span, html body .stApp [data-baseweb="select"] input { color:#0F1A2E !important; -webkit-text-fill-color:#0F1A2E !important; }
html body .stApp [data-baseweb="select"] svg { fill:#4A5A7A !important; }
html body [data-baseweb="popover"] [role="listbox"], html body [data-baseweb="popover"] ul, html body [data-baseweb="menu"] { background:#FFFFFF !important; border:1px solid rgba(15,26,46,.12) !important; }
html body [data-baseweb="popover"] li, html body [data-baseweb="popover"] [role="option"], html body [data-baseweb="menu"] li { background:#FFFFFF !important; color:#0F1A2E !important; }
html body [data-baseweb="popover"] li *, html body [data-baseweb="popover"] [role="option"] * { color:#0F1A2E !important; }
html body [data-baseweb="popover"] li:hover, html body [data-baseweb="popover"] [role="option"]:hover, html body [data-baseweb="popover"] li[aria-selected="true"] { background:rgba(@acc@,.10) !important; }

html body .stApp [data-testid="stRadio"] label[data-baseweb="radio"] > div:first-child { background:#FFFFFF !important; border:2px solid rgba(15,26,46,.38) !important; }
html body .stApp [data-testid="stRadio"] label[data-baseweb="radio"]:has(input:checked) > div:first-child { background:@accx@ !important; border-color:@accx@ !important; }
html body .stApp [data-testid="stRadio"] label[data-baseweb="radio"]:has(input:checked) > div:first-child > div { background:#FFFFFF !important; }
html body .stApp [data-testid="stRadio"] label[data-baseweb="radio"] p { color:#0F1A2E !important; }

/* Streamlit récent (react-aria) */
html body .stApp [data-testid="stSelectbox"] [role="group"], html body .stApp [data-testid="stMultiSelect"] [role="group"] { background:#FFFFFF !important; border:1.5px solid rgba(15,26,46,.18) !important; }
html body .stApp [data-testid="stSelectbox"] input, html body .stApp [data-testid="stSelectbox"] [role="group"] * { color:#0F1A2E !important; -webkit-text-fill-color:#0F1A2E !important; }
html body .stApp [data-testid="stSelectbox"] svg { fill:#4A5A7A !important; color:#4A5A7A !important; }
html body [data-testid="stSelectboxVirtualDropdown"], html body [data-testid="stSelectboxVirtualDropdown"] [role="listbox"] { background:#FFFFFF !important; border:1px solid rgba(15,26,46,.12) !important; border-radius:14px !important; box-shadow:0 18px 40px rgba(15,26,46,.16) !important; }
html body [data-testid="stSelectboxVirtualDropdown"] [role="option"] { background:#FFFFFF !important; }
html body [data-testid="stSelectboxVirtualDropdown"] [role="option"] * { color:#0F1A2E !important; }
html body [data-testid="stSelectboxVirtualDropdown"] [role="option"][data-focused="true"], html body [data-testid="stSelectboxVirtualDropdown"] [role="option"]:hover, html body [data-testid="stSelectboxVirtualDropdown"] [role="option"][data-selected="true"] { background:rgba(@acc@,.12) !important; }
html body .stApp [data-testid="stRadioOption"] > div > div:first-child { background:#FFFFFF !important; border:2px solid rgba(15,26,46,.38) !important; box-shadow:none !important; }
html body .stApp [data-testid="stRadioOption"] > div > div:first-child > div { background:transparent !important; }
html body .stApp [data-testid="stRadioOption"]:has(input:checked) > div > div:first-child { background:@accx@ !important; border-color:@accx@ !important; }
html body .stApp [data-testid="stRadioOption"]:has(input:checked) > div > div:first-child > div { background:#FFFFFF !important; }
html body .stApp [data-testid="stRadioOption"] p { color:#0F1A2E !important; }
html body .stApp [data-testid="stFormSubmitButton"] button, html body .stApp button[data-testid="stBaseButton-primaryFormSubmit"] { background:linear-gradient(135deg,@accx@,@accd@) !important; border:none !important; box-shadow:0 12px 26px rgba(30,100,200,.28) !important; }
html body .stApp [data-testid="stFormSubmitButton"] button p, html body .stApp [data-testid="stFormSubmitButton"] button span { color:#FFFFFF !important; font-weight:800 !important; }
html body .stApp [data-testid="stForm"] { background:#FFFFFF !important; border:1px solid rgba(15,26,46,.12) !important; }

html body .stApp [data-testid="stMetric"] { background:#FFFFFF; border:1px solid rgba(15,26,46,.12); border-radius:18px; padding:.8rem 1rem; }
html body .stApp [data-testid="stMetricLabel"] p, html body .stApp [data-testid="stMetricLabel"] { color:#4A5A7A !important; }
html body .stApp [data-testid="stMetricValue"], html body .stApp [data-testid="stMetricValue"] div { color:#0F1A2E !important; }
html body .stApp [data-testid="stMetricDelta"] { background:rgba(34,197,94,.14) !important; border-radius:999px; padding:2px 10px; width:fit-content; }
html body .stApp [data-testid="stMetricDelta"], html body .stApp [data-testid="stMetricDelta"] div, html body .stApp [data-testid="stMetricDelta"] svg { color:#15803D !important; fill:#15803D !important; }

html body .stApp [data-testid="stTextInput"] input, html body .stApp [data-testid="stTextArea"] textarea { background:#FFFFFF !important; color:#0F1A2E !important; -webkit-text-fill-color:#0F1A2E !important; }
html body .stApp [data-testid="stTextInput"] input::placeholder, html body .stApp [data-testid="stTextArea"] textarea::placeholder { color:#6B7A99 !important; -webkit-text-fill-color:#6B7A99 !important; opacity:1 !important; }
html body .stApp [data-testid="stWidgetLabel"] p, html body .stApp [data-testid="stWidgetLabel"] label { color:#0F1A2E !important; }
html body .stApp [data-testid="stCaptionContainer"], html body .stApp [data-testid="stCaptionContainer"] p { color:#4A5A7A !important; }
/* Contenu des popovers (rendu hors de .stApp, donc sélecteurs sans .stApp) */
html body [data-testid="stPopoverBody"] { background:#FFFFFF !important; color:#0F1A2E !important; }
html body [data-testid="stPopoverBody"] [data-testid="stSelectbox"] [role="group"], html body [data-testid="stPopoverBody"] [data-baseweb="select"] > div { background:#FFFFFF !important; border:1.5px solid rgba(15,26,46,.18) !important; }
html body [data-testid="stPopoverBody"] [data-testid="stSelectbox"] *, html body [data-testid="stPopoverBody"] [data-baseweb="select"] * { color:#0F1A2E !important; -webkit-text-fill-color:#0F1A2E !important; }
html body [data-testid="stPopoverBody"] [data-testid="stSelectbox"] svg { fill:#4A5A7A !important; color:#4A5A7A !important; }
html body [data-testid="stPopoverBody"] input, html body [data-testid="stPopoverBody"] textarea { background:#FFFFFF !important; color:#0F1A2E !important; -webkit-text-fill-color:#0F1A2E !important; }
html body [data-testid="stPopoverBody"] input::placeholder { color:#6B7A99 !important; -webkit-text-fill-color:#6B7A99 !important; opacity:1 !important; }
html body [data-testid="stPopoverBody"] [data-testid="stWidgetLabel"] p, html body [data-testid="stPopoverBody"] label p { color:#0F1A2E !important; }
html body [data-testid="stPopoverBody"] button[kind="secondary"], html body [data-testid="stPopoverBody"] [data-testid="stBaseButton-secondary"] { background:#FFFFFF !important; border:1.5px solid rgba(15,26,46,.18) !important; }
html body [data-testid="stPopoverBody"] button[kind="secondary"] p, html body [data-testid="stPopoverBody"] [data-testid="stBaseButton-secondary"] p { color:#0F1A2E !important; -webkit-text-fill-color:#0F1A2E !important; font-weight:700 !important; }
html body [data-testid="stPopoverBody"] [data-testid="stBaseButton-primary"] p { color:#FFFFFF !important; }
</style>
"""


def apply_widget_fix() -> None:
    if st.session_state.get("theme", "light") != "light":
        return
    acc = str(st.session_state.get("cfg_accent", "#2E6DB4"))
    try:
        from src.ui.css import shade  # type: ignore[import-not-found]
        accd = shade(acc, 0.55)
    except Exception:
        accd = "#1D4E89"
    h = acc.lstrip("#")
    rgb = ",".join(str(int(h[i:i + 2], 16)) for i in (0, 2, 4)) if len(h) == 6 else "46,109,180"
    st.markdown(_CSS.replace("@accx@", acc).replace("@accd@", accd).replace("@acc@", rgb), unsafe_allow_html=True)