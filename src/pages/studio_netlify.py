"""
Surcouche « Netlify » de la page Studio (Analyse) : bannière pastel, titre XXL, pastilles, CTA teal en pilule,
onglets en pastilles, cartes plates. Purement CSS : aucune clé de widget ni logique modifiée.

Usage (dans render_studio_page, APRÈS les autres blocs <style>) :
    from src.pages.studio_netlify import netlify_css
    st.markdown(netlify_css(), unsafe_allow_html=True)
"""
import streamlit as st

_CSS = """
<style>
html body .stApp {
  --nl-teal:@teal@; --nl-tealh:@tealh@; --nl-ink:@ink@; --nl-soft:@soft@; --nl-line:@line@;
  --nl-surf:@surf@; --nl-surf2:@surf2@; --nl-pillbg:@pillbg@; --nl-pillfg:@pillfg@; --nl-hbg:@hbg@;
}
/* ── Bannière ── */
html body .stApp .vs-studio-top { background:var(--nl-hbg) !important; border:1px solid var(--nl-line) !important; box-shadow:none !important; border-radius:28px !important; padding:clamp(2.2rem,5vw,3.6rem) clamp(1rem,4vw,2.6rem) clamp(1.8rem,4vw,2.6rem) !important; }
html body .stApp .vs-studio-title { color:var(--nl-ink) !important; font-weight:800 !important; letter-spacing:-.05em !important; line-height:1.03 !important; font-size:clamp(2.1rem,5.2vw,4.4rem) !important; }
html body .stApp .vs-studio-grad { background:linear-gradient(92deg,#00A99D,#6D5BE8 70%,#E0529C) !important; -webkit-background-clip:text !important; background-clip:text !important; -webkit-text-fill-color:transparent !important; }
html body .stApp .vs-studio-sub { color:var(--nl-soft) !important; }
html body .stApp .vs-studio-kicker { background:@heb@ !important; border:1px solid var(--nl-line) !important; color:var(--nl-ink) !important; backdrop-filter:blur(8px); }
html body .stApp .vs-studio-kicker svg { stroke:var(--nl-teal) !important; color:var(--nl-teal) !important; }
html body .stApp .vs-quick { background:@heb@ !important; border:1px solid var(--nl-line) !important; color:var(--nl-ink) !important; }
html body .stApp .vs-quick svg { stroke:var(--nl-teal) !important; color:var(--nl-teal) !important; }
html body .stApp .vs-quick:hover { background:var(--nl-pillbg) !important; color:var(--nl-pillfg) !important; border-color:var(--nl-pillbg) !important; }
html body .stApp .vs-quick:hover svg { stroke:var(--nl-pillfg) !important; color:var(--nl-pillfg) !important; }
html body .stApp .vs-step { background:@heb@ !important; border:1px solid var(--nl-line) !important; border-radius:16px !important; box-shadow:none !important; }
html body .stApp .vs-step-n { background:var(--nl-teal) !important; border-radius:50% !important; color:#fff !important; }
/* ── Carte du lien ── */
html body .stApp div[data-testid="stVerticalBlock"].st-key-st_link { background:var(--nl-surf) !important; border:1px solid var(--nl-line) !important; border-radius:26px !important; box-shadow:none !important; backdrop-filter:none !important; }
html body .stApp div[data-testid="stVerticalBlock"].st-key-st_link::before { display:none !important; }
html body .stApp div[data-testid="stVerticalBlock"].st-key-st_link [data-testid="stTextInput"] input { border-radius:16px !important; border:1.5px solid var(--nl-line) !important; box-shadow:none !important; background:var(--nl-surf2) !important; }
html body .stApp div[data-testid="stVerticalBlock"].st-key-st_link [data-testid="stTextInput"] input:focus { border-color:var(--nl-teal) !important; box-shadow:0 0 0 4px @tealring@ !important; }
html body .stApp .vs-link-head b svg, html body .stApp .vs-foot-hint svg { stroke:var(--nl-teal) !important; color:var(--nl-teal) !important; }
/* ── Boutons : CTA teal en pilule + secondaires en contour ── */
html body .stApp div[data-testid="stVerticalBlock"].st-key-st_tools .stButton > button { border-radius:999px !important; min-height:54px !important; font-weight:800 !important; transition:transform .2s ease, background .2s ease !important; }
html body .stApp div[data-testid="stVerticalBlock"].st-key-st_tools [data-testid="stColumn"]:first-child .stButton > button,
html body .stApp div[data-testid="stVerticalBlock"].st-key-st_tools [data-testid="column"]:first-child .stButton > button { background:var(--nl-teal) !important; border:none !important; box-shadow:0 10px 26px rgba(0,169,157,.32) !important; }
html body .stApp div[data-testid="stVerticalBlock"].st-key-st_tools [data-testid="stColumn"]:first-child .stButton > button p { color:@ctafg@ !important; }
html body .stApp div[data-testid="stVerticalBlock"].st-key-st_tools [data-testid="stColumn"]:first-child .stButton > button:hover { background:var(--nl-tealh) !important; transform:translateY(-2px) !important; box-shadow:0 14px 30px rgba(0,169,157,.4) !important; }
html body .stApp div[data-testid="stVerticalBlock"].st-key-st_tools [data-testid="stColumn"]:not(:first-child) .stButton > button,
html body .stApp div[data-testid="stVerticalBlock"].st-key-st_tools [data-testid="column"]:not(:first-child) .stButton > button { background:transparent !important; border:1.5px solid var(--nl-ink) !important; color:var(--nl-ink) !important; box-shadow:none !important; }
html body .stApp div[data-testid="stVerticalBlock"].st-key-st_tools [data-testid="stColumn"]:not(:first-child) .stButton > button p { color:var(--nl-ink) !important; }
html body .stApp div[data-testid="stVerticalBlock"].st-key-st_tools [data-testid="stColumn"]:not(:first-child) .stButton > button:hover { background:var(--nl-pillbg) !important; border-color:var(--nl-pillbg) !important; }
html body .stApp div[data-testid="stVerticalBlock"].st-key-st_tools [data-testid="stColumn"]:not(:first-child) .stButton > button:hover p { color:var(--nl-pillfg) !important; }
html body .stApp .claude-chip { background:var(--nl-surf) !important; border:1px solid var(--nl-line) !important; }
/* ── Résultats ── */
html body .stApp .vs-result-hero { background:var(--nl-hbg) !important; border:1px solid var(--nl-line) !important; box-shadow:none !important; border-radius:24px !important; }
html body .stApp .vs-score { background:rgba(0,169,157,.10) !important; border-color:rgba(0,169,157,.30) !important; color:var(--nl-teal) !important; }
html body .stApp .vs-metric, html body .stApp .vs-insight, html body .stApp .vs-section-card { border-radius:16px !important; box-shadow:none !important; border:1px solid var(--nl-line) !important; background:var(--nl-surf) !important; }
html body .stApp .vs-section-card:hover, html body .stApp .vs-insight:hover { border-color:var(--nl-teal) !important; box-shadow:none !important; }
html body .stApp .vs-section-num { background:var(--nl-teal) !important; border-radius:50% !important; }
html body .stApp .vs-keyword { background:rgba(0,169,157,.09) !important; border-color:rgba(0,169,157,.28) !important; }
html body .stApp .vs-action { background:rgba(0,169,157,.07) !important; border-color:rgba(0,169,157,.25) !important; border-radius:14px !important; }
/* ── Onglets : sélecteur en pastilles (actif = pilule noire) — compatible anciennes et nouvelles versions de Streamlit ── */
html body .stApp [data-testid="stTabs"] [role="tablist"] { background:var(--nl-surf2) !important; border:1px solid var(--nl-line) !important; border-radius:999px !important; padding:.3rem !important; width:fit-content; max-width:100%; gap:.2rem !important; overflow-x:auto; scrollbar-width:none; }
html body .stApp [data-testid="stTabs"] [role="tablist"]::-webkit-scrollbar { display:none; }
html body .stApp [data-testid="stTabs"] [role="tablist"] [data-baseweb="tab-highlight"], html body .stApp [data-testid="stTabs"] [role="tablist"] [data-baseweb="tab-border"],
html body .stApp [data-testid="stTabs"] [role="tablist"] > div:not([role="tab"]):empty { display:none !important; }
html body .stApp [data-testid="stTabs"] [role="tab"] { background:transparent !important; border:none !important; box-shadow:none !important; border-radius:999px !important; padding:.5rem 1.1rem !important; height:auto !important; flex:none; white-space:nowrap; }
html body .stApp [data-testid="stTabs"] [role="tab"] p { color:var(--nl-soft) !important; font-weight:700 !important; margin:0 !important; }
html body .stApp [data-testid="stTabs"] [role="tab"][aria-selected="true"] { background:var(--nl-pillbg) !important; }
html body .stApp [data-testid="stTabs"] [role="tab"][aria-selected="true"] p { color:var(--nl-pillfg) !important; }
@media (max-width:768px) {
  html body .stApp .vs-studio-title { font-size:2rem !important; }
  html body .stApp .vs-studio-top { border-radius:22px !important; }
}
</style>
"""


def netlify_css() -> str:
    light = st.session_state.get("theme", "light") == "light"
    tok = {
        "teal": "#00A99D" if light else "#2DD4BF", "tealh": "#008F85" if light else "#5EEAD4",
        "ink": "#0F1A2E" if light else "#F5F7FB", "soft": "#4A5A7A" if light else "#B9C6E2",
        "line": "rgba(15,26,46,.10)" if light else "rgba(255,255,255,.12)",
        "surf": "#FFFFFF" if light else "#111827", "surf2": "#F7F9FC" if light else "#0B1220",
        "pillbg": "#0F1A2E" if light else "#F8FAFC", "pillfg": "#FFFFFF" if light else "#0B1220",
        "heb": "rgba(255,255,255,.75)" if light else "rgba(255,255,255,.07)",
        "tealring": "rgba(0,169,157,.20)" if light else "rgba(45,212,191,.25)",
        "ctafg": "#FFFFFF" if light else "#06201D",
        "hbg": ("linear-gradient(180deg,#FFFFFF 0%,#E6F6F3 34%,#ECE8FB 68%,#FDEBF2 100%)" if light else
                "radial-gradient(700px 360px at 20% 0%,rgba(45,212,191,.20),transparent 65%),radial-gradient(700px 360px at 85% 10%,rgba(139,92,246,.20),transparent 65%),linear-gradient(180deg,#0B1220,#0E172B)"),
    }
    css = _CSS
    for k, v in tok.items():
        css = css.replace(f"@{k}@", v)
    return css