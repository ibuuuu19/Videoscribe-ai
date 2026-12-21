"""
Barre latérale repliable en « rail d'icônes » (comme NotebookLM).

Quand l'utilisateur replie le menu, au lieu de le faire disparaître, on garde une colonne étroite
(76 px) avec le logo, les icônes de navigation (info-bulle au survol), l'avatar, et le bouton pour déplier.
CSS pur + un petit script qui copie le libellé de chaque bouton dans son attribut `title`.
S'applique uniquement sur grand écran (≥ 900 px) ; le mobile garde ses barres haut/bas.
"""
import streamlit as st
import streamlit.components.v1 as components

_S = 'html body .stApp section[data-testid="stSidebar"][data-collapsed="true"]'


def inject(accent: str = "#2E6DB4", ink: str = "#0F1A2E", unread: int = 0) -> None:
    badge = ""
    if unread > 0:   # pastille du nombre de notifications, à côté de l'icône cloche (le libellé « (n) » est masqué dans le rail)
        txt = "9+" if unread > 9 else str(int(unread))
        badge = (f'{_S} .st-key-nav_notifs .stButton > button::after {{ content:"{txt}"; position:absolute; top:-5px; right:-5px; min-width:20px; height:20px; padding:0 5px; '
                 f'box-sizing:border-box; border-radius:999px; background:#EF4444; color:#fff; font-size:11px; font-weight:800; line-height:20px; text-align:center; '
                 f'border:2px solid #0A1019; box-shadow:0 2px 8px rgba(239,68,68,.45); pointer-events:none; }}')
    _O = 'html body .stApp section[data-testid="stSidebar"]:not([data-collapsed="true"])'
    opened = f"""
/* ── menu déplié : lignes alignées à gauche, pastille d'icône en verre (même langage que le rail et le Studio) ── */
{_O} [data-testid="stSidebarUserContent"] {{ padding:0 .75rem 1rem !important; }}
{_O} .qcap {{ text-align:left !important; font-size:.68rem !important; font-weight:800 !important; letter-spacing:.14em !important; text-transform:uppercase; opacity:.55; margin:1.1rem .35rem .45rem !important; }}
{_O} .qbrand {{ justify-content:flex-start !important; padding:.2rem .35rem .4rem !important; }}
{_O} .stButton {{ margin:.14rem 0 !important; }}
{_O} [data-testid="stSidebarUserContent"] [data-testid="stVerticalBlock"] {{ gap:.1rem !important; }}
{_O} .stButton > button {{ width:100% !important; min-height:46px !important; padding:.3rem .6rem .3rem .4rem !important; justify-content:flex-start !important; text-align:left !important;
   border-radius:14px !important; border:1px solid transparent !important; background:transparent !important; box-shadow:none !important; position:relative;
   transition:background .2s ease,border-color .2s ease,transform .25s cubic-bezier(.34,1.56,.64,1) !important; }}
{_O} .stButton > button > div, {_O} .stButton > button p {{ justify-content:flex-start !important; text-align:left !important; width:100%; margin:0 !important; }}
{_O} .stButton > button p {{ display:flex !important; align-items:center; gap:.75rem; font-weight:700 !important; font-size:.96rem !important; }}
{_O} .stButton > button p .vs-ic {{ flex:none; width:36px; height:36px; border-radius:11px; display:inline-flex !important; align-items:center; justify-content:center; margin:0 !important;
   background:linear-gradient(145deg,color-mix(in srgb,currentColor 10%,transparent),color-mix(in srgb,currentColor 3%,transparent));
   border:1px solid color-mix(in srgb,currentColor 12%,transparent); box-shadow:inset 0 1px 0 rgba(255,255,255,.16); transition:background .2s ease,box-shadow .2s ease; }}
{_O} .stButton > button p .vs-ic svg {{ width:19px !important; height:19px !important; }}
{_O} .stButton > button:hover {{ background:color-mix(in srgb,currentColor 7%,transparent) !important; transform:translateX(2px); }}
{_O} .stButton > button:hover .vs-ic {{ background:linear-gradient(145deg,{accent}33,{accent}0d); box-shadow:0 6px 16px {accent}30; }}
{_O} .stButton > button:hover .vs-ic, {_O} .stButton > button:hover .vs-ic svg {{ color:{accent} !important; }}
{_O} .stButton > button[kind="primary"], {_O} .stButton > button[data-testid="stBaseButton-primary"] {{
   background:linear-gradient(90deg,{accent}2b,{accent}0a) !important; border-color:{accent}55 !important; box-shadow:0 8px 22px {accent}1f !important; }}
{_O} .stButton > button[kind="primary"] .vs-ic, {_O} .stButton > button[data-testid="stBaseButton-primary"] .vs-ic {{
   background:linear-gradient(145deg,{accent},color-mix(in srgb,{accent} 55%,#0F1A2E)); border-color:transparent; box-shadow:0 6px 16px {accent}66; }}
{_O} .stButton > button[kind="primary"] .vs-ic, {_O} .stButton > button[kind="primary"] .vs-ic svg,
{_O} .stButton > button[data-testid="stBaseButton-primary"] .vs-ic, {_O} .stButton > button[data-testid="stBaseButton-primary"] .vs-ic svg {{ color:#fff !important; }}
{_O} .stButton > button[kind="primary"]::before, {_O} .stButton > button[data-testid="stBaseButton-primary"]::before {{
   content:""; position:absolute; left:-.75rem; top:22%; bottom:22%; width:4px; border-radius:0 4px 4px 0; background:{accent}; box-shadow:0 0 12px {accent}; }}
{_O} .st-key-nav_notifs .stButton > button::after, {_O} .st-key-nav_notifs button::after {{ content:none; }}
@keyframes vsNavIn {{ from {{ opacity:0; transform:translateX(-10px); }} to {{ opacity:1; transform:none; }} }}
{_O} .stButton, {_O} .qcap {{ animation:vsNavIn .38s cubic-bezier(.22,1,.36,1) both; }}
{_O} .stButton:nth-of-type(2) {{ animation-delay:.03s; }} {_O} .stButton:nth-of-type(3) {{ animation-delay:.06s; }} {_O} .stButton:nth-of-type(4) {{ animation-delay:.09s; }}
{_O} .stButton:nth-of-type(5) {{ animation-delay:.12s; }} {_O} .stButton:nth-of-type(6) {{ animation-delay:.15s; }} {_O} .stButton:nth-of-type(7) {{ animation-delay:.18s; }}
{_O} .stButton:nth-of-type(8) {{ animation-delay:.21s; }} {_O} .stButton:nth-of-type(9) {{ animation-delay:.24s; }}
"""
    _ico = ("url(\"data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' "
            "stroke-linecap='round' stroke-linejoin='round'><rect x='3' y='3' width='18' height='18' rx='4'/><path d='M9.5 3v18'/></svg>\")")
    _dark = st.session_state.get("theme", "light") == "dark"
    _ink = "#F8FAFC" if _dark else "#0F1A2E"
    _tile_bg = "rgba(255,255,255,.07)" if _dark else "#FFFFFF"
    _tip_bg = "#26334D" if _dark else "#0F1A2E"
    _tip_bd = "rgba(255,255,255,.14)" if _dark else "rgba(15,26,46,.9)"
    _tile_bd = "rgba(255,255,255,.18)" if _dark else "rgba(15,26,46,.16)"
    _L = ['html body .stApp [data-testid="stSidebarCollapseButton"] button', 'html body .stApp [data-testid="stExpandSidebarButton"]']
    _T = ", ".join(_L)
    _TC = ", ".join(f"{x} {c}" for x in _L for c in ("svg", "span", '[data-testid="stIconMaterial"]'))
    _TA = ", ".join(f"{x}::after" for x in _L)
    _TH = ", ".join(f"{x}:hover" for x in _L)
    _THA = ", ".join(f"{x}:hover::after" for x in _L)
    toggle = f"""
/* ── bouton ouvrir/fermer : même pictogramme « panneau » que le Studio, à la place des chevrons natifs ── */
{_T} {{ position:relative; width:42px !important; height:42px !important; min-height:42px !important; padding:0 !important; border-radius:13px !important; display:flex !important; align-items:center; justify-content:center;
   border:1px solid color-mix(in srgb,currentColor 14%,transparent) !important; background:linear-gradient(145deg,color-mix(in srgb,currentColor 9%,transparent),color-mix(in srgb,currentColor 3%,transparent)) !important;
   box-shadow:inset 0 1px 0 rgba(255,255,255,.16),0 4px 12px rgba(15,26,46,.08) !important; cursor:pointer; transition:transform .25s cubic-bezier(.34,1.56,.64,1),border-color .2s,box-shadow .2s !important; }}
{_TC} {{ display:none !important; }}
{_T} {{ color:{_ink} !important; background:{_tile_bg} !important; border-color:{_tile_bd} !important; opacity:1 !important; visibility:visible !important; box-shadow:0 4px 14px rgba(15,26,46,.12) !important; }}
{_TA} {{ background:{_ink}; }}
{_TH} {{ border-color:{accent}88 !important; }}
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
{_TH} {{ transform:translateY(-1px) scale(1.05); border-color:{accent}88 !important; box-shadow:0 8px 20px {accent}33 !important; }}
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
{_S} .stButton > button {{ width:48px !important; min-width:48px !important; height:48px !important; min-height:48px !important; padding:0 !important; margin:0 auto !important;
   display:flex !important; align-items:center !important; justify-content:center !important; border-radius:15px !important; }}
{_S} .stButton {{ display:flex; justify-content:center; }}
{_S} .stButton > button p {{ font-size:0 !important; margin:0 !important; display:flex !important; align-items:center; justify-content:center; line-height:0 !important; }}
{_S} .stButton > button p .vs-ic {{ font-size:16px !important; margin:0 !important; display:inline-flex !important; }}
{_S} .stButton > button p .vs-ic svg {{ width:22px !important; height:22px !important; }}
{_S} .stButton > button:hover {{ transform:scale(1.06); }}
/* ── icônes premium : tuiles en verre, actif = dégradé + halo ── */
{_S} .stButton > button {{ position:relative; background:linear-gradient(145deg,color-mix(in srgb,currentColor 9%,transparent),color-mix(in srgb,currentColor 3%,transparent)) !important;
   border:1px solid color-mix(in srgb,currentColor 12%,transparent) !important; box-shadow:inset 0 1px 0 rgba(255,255,255,.18),0 4px 12px rgba(15,26,46,.07) !important;
   transition:transform .28s cubic-bezier(.34,1.56,.64,1),background .25s ease,box-shadow .25s ease,border-color .25s ease !important; }}
{_S} .stButton > button:hover {{ transform:translateY(-2px) scale(1.05) !important; border-color:{accent}88 !important;
   background:linear-gradient(145deg,{accent}2e,{accent}0d) !important; box-shadow:inset 0 1px 0 rgba(255,255,255,.25),0 10px 22px {accent}38 !important; }}
{_S} .stButton > button:hover .vs-ic, {_S} .stButton > button:hover svg {{ color:{accent} !important; }}
{_S} .stButton > button[kind="primary"], {_S} .stButton > button[data-testid="stBaseButton-primary"] {{
   background:linear-gradient(145deg,{accent},color-mix(in srgb,{accent} 55%,#0F1A2E)) !important; border-color:transparent !important; color:#fff !important;
   box-shadow:inset 0 1px 0 rgba(255,255,255,.35),0 10px 24px {accent}66,0 0 0 3px {accent}22 !important; }}
{_S} .stButton > button[kind="primary"] .vs-ic, {_S} .stButton > button[kind="primary"] svg,
{_S} .stButton > button[data-testid="stBaseButton-primary"] .vs-ic, {_S} .stButton > button[data-testid="stBaseButton-primary"] svg {{ color:#fff !important; }}
{_S} .stButton > button[kind="primary"]::before, {_S} .stButton > button[data-testid="stBaseButton-primary"]::before {{
   content:""; position:absolute; left:-9px; top:25%; bottom:25%; width:4px; border-radius:0 4px 4px 0; background:{accent}; box-shadow:0 0 12px {accent}; }}
{_S} .stButton {{ margin:.18rem 0 !important; }}
{_S} .user-card {{ padding:.35rem 0 !important; background:transparent !important; border:0 !important; box-shadow:none !important; display:flex; justify-content:center; }}
{_S} .user-card .user-row {{ justify-content:center !important; }}
{_S} .user-card .uname, {_S} .user-card .chev {{ display:none !important; }}
{_S} [data-testid="stPopover"] button {{ width:48px !important; }}
/* bouton natif « déplier » : épinglé en haut du rail */
html body .stApp [data-testid="stExpandSidebarButton"], html body .stApp [data-testid="stSidebarCollapsedControl"] {{ position:fixed !important; left:16px !important; top:12px !important; z-index:1000002 !important; display:flex !important; }}
html body .stApp:has(section[data-testid="stSidebar"][data-collapsed="true"]) header[data-testid="stHeader"] {{ z-index:1000003 !important; }}
html body .stApp [data-testid="stExpandSidebarButton"] {{ width:42px !important; height:42px !important; border-radius:13px !important; left:17px !important; top:10px !important; }}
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