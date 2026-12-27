"""
Barre latérale repliable en « rail d'icônes » (comme NotebookLM).

Quand l'utilisateur replie le menu, au lieu de le faire disparaître, on garde une colonne étroite
(76 px) avec le logo, les icônes de navigation (info-bulle au survol), l'avatar, et le bouton pour déplier.
CSS pur + un petit script qui copie le libellé de chaque bouton dans son attribut `title`.
S'applique uniquement sur grand écran (≥ 900 px) ; le mobile garde ses barres haut/bas.
"""
import re
import streamlit as st
import streamlit.components.v1 as components

def _nl_acc(light: bool = True):
    """Couleur d'accent : celle choisie dans Paramètres › Général ; teal Netlify tant que l'accent est celui par défaut (bleu)."""
    teal, tealh = ("#00A99D", "#008F85") if light else ("#2DD4BF", "#5EEAD4")
    try:
        c = str(st.session_state.get("cfg_accent") or "").strip().lower()
    except Exception:
        c = ""
    if not re.fullmatch(r"#[0-9a-f]{6}", c) or c == "#2e6db4":
        return teal, tealh
    r, g, b = (int(c[i:i + 2], 16) for i in (1, 3, 5))
    f = 0.82 if light else 1.25
    h = "#%02x%02x%02x" % tuple(max(0, min(255, int(v * f))) for v in (r, g, b))
    return c, h


def _cta(c: str) -> str:
    r, g, b = (int(c[i:i + 2], 16) for i in (1, 3, 5))
    return "#06201D" if (0.299 * r + 0.587 * g + 0.114 * b) > 150 else "#FFFFFF"


_S = 'html body .stApp section[data-testid="stSidebar"][data-collapsed="true"]'


def inject(accent: str = "#00A99D", ink: str = "#0F1A2E", unread: int = 0) -> None:
    _dk = st.session_state.get("theme", "light") == "dark"
    accent, _acct = _nl_acc(not _dk)                   # accent choisi dans Paramètres (teal par défaut)
    _hov = "rgba(255,255,255,.06)" if _dk else "rgba(15,26,46,.05)"
    _line = "rgba(255,255,255,.10)" if _dk else "rgba(15,26,46,.10)"
    badge = ""
    if unread > 0:   # pastille du nombre de notifications, à côté de l'icône cloche (le libellé « (n) » est masqué dans le rail)
        txt = "9+" if unread > 9 else str(int(unread))
        badge = (f'{_S} .st-key-nav_notifs .stButton > button::after {{ content:"{txt}"; position:absolute; top:-5px; right:-5px; min-width:20px; height:20px; padding:0 5px; '
                 f'box-sizing:border-box; border-radius:999px; background:#EF4444; color:#fff; font-size:11px; font-weight:800; line-height:20px; text-align:center; '
                 f'border:2px solid #0A1019; box-shadow:none; pointer-events:none; }}')
    _O = 'html body .stApp section[data-testid="stSidebar"]:not([data-collapsed="true"])'
    _act = f"color-mix(in srgb,{accent} 14%,transparent)"
    opened = f"""
/* ── menu déplié : lignes sobres, icônes nues, actif = fond teal doux ── */
{_O} [data-testid="stSidebarUserContent"] {{ padding:0 .8rem 1rem !important; }}
{_O} .qcap {{ text-align:left !important; font-size:.66rem !important; font-weight:700 !important; letter-spacing:.12em !important; text-transform:uppercase; opacity:.5; margin:1.2rem .5rem .4rem !important; }}
{_O} .qbrand {{ justify-content:flex-start !important; padding:.2rem .4rem .5rem !important; }}
{_O} .stButton {{ margin:.08rem 0 !important; }}
{_O} [data-testid="stSidebarUserContent"] [data-testid="stVerticalBlock"] {{ gap:.05rem !important; }}
{_O} .stButton > button {{ width:100% !important; min-height:42px !important; padding:.3rem .7rem !important; justify-content:flex-start !important; text-align:left !important;
   border-radius:12px !important; border:0 !important; background:transparent !important; box-shadow:none !important; position:relative;
   transition:background .15s ease,color .15s ease !important; }}
{_O} .stButton > button > div, {_O} .stButton > button p {{ justify-content:flex-start !important; text-align:left !important; width:100%; margin:0 !important; }}
{_O} .stButton > button p {{ display:flex !important; align-items:center; gap:.7rem; font-weight:600 !important; font-size:.92rem !important; letter-spacing:-.005em; }}
{_O} .stButton > button p .vs-ic {{ flex:none; width:24px; height:24px; border-radius:0; display:inline-flex !important; align-items:center; justify-content:center; margin:0 !important;
   background:none !important; border:0 !important; box-shadow:none !important; opacity:.78; transition:color .15s ease,opacity .15s ease; }}
{_O} .stButton > button p .vs-ic svg {{ width:20px !important; height:20px !important; stroke-width:1.9; }}
{_O} .stButton > button:hover {{ background:{_hov} !important; transform:none !important; }}
{_O} .stButton > button:hover .vs-ic {{ opacity:1; }}
{_O} .stButton > button[kind="primary"], {_O} .stButton > button[data-testid="stBaseButton-primary"] {{
   background:{_act} !important; box-shadow:none !important; }}
{_O} .stButton > button[kind="primary"] p, {_O} .stButton > button[data-testid="stBaseButton-primary"] p {{ color:{_acct} !important; font-weight:700 !important; }}
{_O} .stButton > button[kind="primary"] .vs-ic, {_O} .stButton > button[kind="primary"] .vs-ic svg,
{_O} .stButton > button[data-testid="stBaseButton-primary"] .vs-ic, {_O} .stButton > button[data-testid="stBaseButton-primary"] .vs-ic svg {{ color:{_acct} !important; opacity:1; }}
{_O} .stButton > button[kind="primary"]::before, {_O} .stButton > button[data-testid="stBaseButton-primary"]::before {{
   content:""; position:absolute; left:-.8rem; top:24%; bottom:24%; width:3px; border-radius:0 3px 3px 0; background:{accent}; box-shadow:none; }}
{_O} .st-key-nav_notifs .stButton > button::after, {_O} .st-key-nav_notifs button::after {{ content:none; }}
@keyframes vsNavIn {{ from {{ opacity:0; transform:translateX(-6px); }} to {{ opacity:1; transform:none; }} }}
{_O} .stButton, {_O} .qcap {{ animation:vsNavIn .3s cubic-bezier(.22,1,.36,1) both; }}
{_O} .stButton:nth-of-type(2) {{ animation-delay:.02s; }} {_O} .stButton:nth-of-type(3) {{ animation-delay:.04s; }} {_O} .stButton:nth-of-type(4) {{ animation-delay:.06s; }}
{_O} .stButton:nth-of-type(5) {{ animation-delay:.08s; }} {_O} .stButton:nth-of-type(6) {{ animation-delay:.10s; }} {_O} .stButton:nth-of-type(7) {{ animation-delay:.12s; }}
{_O} .stButton:nth-of-type(8) {{ animation-delay:.14s; }} {_O} .stButton:nth-of-type(9) {{ animation-delay:.16s; }}
"""
    _ico = ("url(\"data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' "
            "stroke-linecap='round' stroke-linejoin='round'><rect x='3' y='3' width='18' height='18' rx='4'/><path d='M9.5 3v18'/></svg>\")")
    _dark = _dk
    _ink = "#F8FAFC" if _dark else "#0F1A2E"
    _tile_bg = "rgba(255,255,255,.04)" if _dark else "#FFFFFF"
    _tip_bg = "#26334D" if _dark else "#0F1A2E"
    _tip_bd = "rgba(255,255,255,.14)" if _dark else "rgba(15,26,46,.9)"
    _tile_bd = "rgba(255,255,255,.14)" if _dark else "rgba(15,26,46,.14)"
    _L = ['html body .stApp [data-testid="stSidebarCollapseButton"] button', 'html body .stApp [data-testid="stExpandSidebarButton"]']
    _T = ", ".join(_L)
    _TC = ", ".join(f"{x} {c}" for x in _L for c in ("svg", "span", '[data-testid="stIconMaterial"]'))
    _TA = ", ".join(f"{x}::after" for x in _L)
    _TH = ", ".join(f"{x}:hover" for x in _L)
    _THA = ", ".join(f"{x}:hover::after" for x in _L)
    toggle = f"""
/* ── bouton ouvrir/fermer : même pictogramme « panneau » que le Studio, à la place des chevrons natifs ── */
{_T} {{ position:relative; width:40px !important; height:40px !important; min-height:40px !important; padding:0 !important; border-radius:50% !important; display:flex !important; align-items:center; justify-content:center;
   border:1px solid {_line} !important; background:transparent !important; box-shadow:none !important; cursor:pointer; transition:background .15s,border-color .15s !important; }}
{_TC} {{ display:none !important; }}
{_T} {{ color:{_ink} !important; background:{_tile_bg} !important; border-color:{_tile_bd} !important; opacity:1 !important; visibility:visible !important; box-shadow:none !important; }}
{_TA} {{ background:{_ink}; }}
{_TH} {{ border-color:{accent} !important; background:{_hov} !important; }}
{_THA} {{ background:{accent}; }}
/* info-bulles : lisibles, retour à la ligne, jamais coupées par le bord de l'écran */
html body [data-testid="stTooltipContent"] {{ max-width:210px !important; white-space:normal !important; user-select:none !important; font-size:.8rem !important; font-weight:600 !important; line-height:1.35 !important;
   padding:.45rem .7rem !important; border-radius:10px !important; box-shadow:0 10px 28px rgba(15,26,46,.28) !important; text-align:center; }}
html body [data-testid="stTooltipContent"] * {{ user-select:none !important; }}
html body [data-testid="stTooltipContent"], html body [data-baseweb="tooltip"] [data-testid="stTooltipContent"] {{ background:{_tip_bg} !important; color:#F8FAFC !important; border:1px solid {_tip_bd} !important; }}
html body [data-testid="stTooltipContent"] *, html body [data-testid="stTooltipContent"] p, html body [data-testid="stTooltipContent"] span {{ color:#F8FAFC !important; -webkit-text-fill-color:#F8FAFC !important; opacity:1 !important; }}
html body [data-baseweb="popover"]:has([data-testid="stTooltipContent"]) > div, html body [data-baseweb="popover"]:has([data-testid="stTooltipContent"]) [data-baseweb="popover"] {{ background:transparent !important; box-shadow:none !important; }}
/* carte utilisateur : supprime le fond sombre du bouton popover superposé */
html body .stApp section[data-testid="stSidebar"] [data-testid="stPopover"], html body .stApp section[data-testid="stSidebar"] [data-testid="stPopover"] > div,
html body .stApp section[data-testid="stSidebar"] [data-testid="stPopover"] button {{ background:transparent !important; background-image:none !important; border:0 !important; box-shadow:none !important; }}
{_TA} {{ content:""; width:20px; height:20px; background:currentColor; -webkit-mask:{_ico} center/contain no-repeat; mask:{_ico} center/contain no-repeat; transition:background .2s; }}
{_TH} {{ border-color:{accent} !important; box-shadow:none !important; }}
{_THA} {{ background:{accent}; }}
"""
    css = f"""<style>
@media (min-width: 900px) {{
{opened}{toggle}
{_S} {{ width:76px !important; min-width:76px !important; max-width:76px !important; transform:none !important; margin-left:0 !important; visibility:visible !important; }}
{_S} > div, {_S} [data-testid="stSidebarContent"] {{ width:76px !important; overflow-x:hidden !important; }}
{_S} [data-testid="stSidebarHeader"] {{ padding:.7rem 0 .3rem !important; justify-content:center !important; display:flex !important; }}
{_S} [data-testid="stSidebarHeader"] > *:not([data-testid="stSidebarCollapseButton"]) {{ display:none !important; }}
{_S} [data-testid="stSidebarCollapseButton"] {{ margin:0 auto !important; display:flex !important; justify-content:center; }}
{_S} [data-testid="stSidebarCollapseButton"] svg {{ transform:rotate(180deg); }}
{_S} [data-testid="stSidebarUserContent"] {{ padding:0 !important; }}
{_S} .qbrand {{ justify-content:center !important; padding:.2rem 0 .5rem !important; }}
{_S} .qbrand > span:first-child {{ flex:none !important; margin:0 auto !important; }}
{_S} .qbrand > span:not(:first-child) {{ display:none !important; }}
{_S} .qcap {{ height:1px !important; margin:.5rem .7rem !important; padding:0 !important; font-size:0 !important; background:rgba(120,140,170,.25); overflow:hidden; }}
{_S} .stButton > button {{ width:46px !important; min-width:46px !important; height:46px !important; min-height:46px !important; padding:0 !important; margin:0 auto !important;
   display:flex !important; align-items:center !important; justify-content:center !important; border-radius:14px !important; position:relative;
   background:transparent !important; border:0 !important; box-shadow:none !important; transition:background .15s ease,color .15s ease !important; }}
{_S} .stButton {{ display:flex; justify-content:center; }}
{_S} .stButton > button p {{ font-size:0 !important; margin:0 !important; display:flex !important; align-items:center; justify-content:center; line-height:0 !important; }}
{_S} .stButton > button p .vs-ic {{ font-size:16px !important; margin:0 !important; display:inline-flex !important; opacity:.8; }}
{_S} .stButton > button p .vs-ic svg {{ width:22px !important; height:22px !important; stroke-width:1.9; }}
{_S} .stButton > button:hover {{ transform:none !important; background:{_hov} !important; }}
{_S} .stButton > button:hover .vs-ic, {_S} .stButton > button:hover svg {{ opacity:1; }}
{_S} .stButton > button[kind="primary"], {_S} .stButton > button[data-testid="stBaseButton-primary"] {{
   background:color-mix(in srgb,{accent} 16%,transparent) !important; box-shadow:none !important; }}
{_S} .stButton > button[kind="primary"] .vs-ic, {_S} .stButton > button[kind="primary"] svg,
{_S} .stButton > button[data-testid="stBaseButton-primary"] .vs-ic, {_S} .stButton > button[data-testid="stBaseButton-primary"] svg {{ color:{_acct} !important; opacity:1; }}
{_S} .stButton > button[kind="primary"]::before, {_S} .stButton > button[data-testid="stBaseButton-primary"]::before {{
   content:""; position:absolute; left:-15px; top:26%; bottom:26%; width:3px; border-radius:0 3px 3px 0; background:{accent}; box-shadow:none; }}
{_S} .stButton {{ margin:.12rem 0 !important; }}
{_S} .user-card {{ padding:.35rem 0 !important; background:transparent !important; border:0 !important; box-shadow:none !important; display:flex; justify-content:center; }}
{_S} .user-card .user-row {{ justify-content:center !important; }}
{_S} .user-card .uname, {_S} .user-card .chev {{ display:none !important; }}
{_S} [data-testid="stPopover"] button {{ width:48px !important; }}
/* bouton natif « déplier » : épinglé en haut du rail */
html body .stApp [data-testid="stExpandSidebarButton"], html body .stApp [data-testid="stSidebarCollapsedControl"] {{ position:fixed !important; left:16px !important; top:12px !important; z-index:1000002 !important; display:flex !important; }}
html body .stApp:has(section[data-testid="stSidebar"][data-collapsed="true"]) header[data-testid="stHeader"] {{ z-index:1000003 !important; }}
html body .stApp [data-testid="stExpandSidebarButton"] {{ width:40px !important; height:40px !important; border-radius:50% !important; left:18px !important; top:10px !important; }}
{_S} [data-testid="stSidebarContent"] {{ padding-top:3.6rem !important; }}
{badge}
}}
</style>"""
    st.markdown(css, unsafe_allow_html=True)
    components.html("""<script>
(function(){var d=window.parent.document,t=null;
function tag(){try{d.querySelectorAll('[data-testid="stSidebar"] .stButton button').forEach(function(b){
 var p=b.querySelector('p');if(!p)return;var x=(p.textContent||'').trim();if(x&&b.title!==x)b.title=x;});}catch(e){}}
new MutationObserver(function(){clearTimeout(t);t=setTimeout(tag,250);}).observe(d.body,{childList:true,subtree:true});tag();})();
</script>""", height=0)