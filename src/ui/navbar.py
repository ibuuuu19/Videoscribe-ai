"""
Barre de navigation publique — FIXE (toujours visible), verre dépoli, premium.

· `position: fixed` : reste en haut pendant tout le défilement (l'ancienne barre « sticky » sortait de l'écran).
· Supprime l'espace vide au-dessus de la page (en-tête Streamlit masqué, marge haute = hauteur exacte de la barre).
· Page active soulignée, bouton « Créer un compte » en dégradé, bascule clair/sombre en pastille ronde.
· Mobile (≤ 900 px) : ligne 1 = marque + CTA + thème ; ligne 2 = les 4 liens.
· Mêmes clés de boutons qu'avant (ln_home, ln_about, ln_contact, ln_login, ln_register, ln_theme) et même logique.

N'utilise PAS le marqueur `.lnav` : les anciennes règles globales `:has(.lnav)` (sticky + habillage de TOUS les boutons
de la page) ne s'appliquent donc plus.
"""
import html as _html
import streamlit as st

from src.ui.i18n import T
from src.ui.components import logo_html
from src.ui.layout import _toggle_theme

_ACTIVE = {"accueil": "ln_home", "about": "ln_about", "contact": "ln_contact", "login": "ln_login"}


def _css() -> None:
    light = st.session_state.get("theme", "light") == "light"
    ink = "#0F1A2E" if light else "#E8EEF8"
    soft = "#4A5A7A" if light else "rgba(203,213,225,.85)"
    bg = "rgba(255,255,255,.92)" if light else "rgba(7,11,20,.78)"
    line = "rgba(15,26,46,.08)" if light else "rgba(255,255,255,.09)"
    hov = "rgba(46,109,180,.09)" if light else "rgba(255,255,255,.08)"
    acc = "#2E6DB4" if light else "#7DB2FF"
    shadow = "0 10px 34px rgba(15,26,46,.07)" if light else "0 12px 36px rgba(0,0,0,.45)"
    teal = "#00A99D" if light else "#2DD4BF"
    pill = "#0F1A2E" if light else "#F8FAFC"
    pillfg = "#fff" if light else "#0B1220"
    act = _ACTIVE.get(st.session_state.get("page", "accueil"))
    act_css = ""
    if act:
        act_css = (f'html body .stApp .st-key-vsnav .st-key-{act} button p{{color:{acc} !important;}}'
                   f'html body .stApp .st-key-vsnav .st-key-{act} button::after{{content:"";position:absolute;left:28%;right:28%;bottom:3px;height:2px;'
                   f'border-radius:2px;background:{teal};}}')
    V = 'html body .stApp div[data-testid="stVerticalBlock"].st-key-vsnav'
    st.markdown(f"""<style>
header[data-testid="stHeader"]{{display:none !important;}}
/* éléments « invisibles » (blocs <style>, iframes de scripts de hauteur 0) : sortis du flux, sinon chacun ajoute 1 rem d'espace vide */
html body .stApp div[data-testid="stMainBlockContainer"] div[data-testid="stElementContainer"]:has(style):not(:has(.vsp-w)):not(:has(.vsn-brand)),
html body .stApp div[data-testid="stMainBlockContainer"] div[data-testid="stElementContainer"]:has(iframe[height="0"]){{position:absolute !important;width:0 !important;height:0 !important;overflow:hidden !important;margin:0 !important;}}
html body .stApp div[data-testid="stMainBlockContainer"], html body .stApp section.main > div.block-container{{padding-top:5.3rem !important;}}
{V}{{position:fixed !important;top:0;left:0;right:0;width:100% !important;max-width:100% !important;z-index:1000001;margin:0 !important;gap:0 !important;
  padding:.5rem 0 !important;background:{bg} !important;backdrop-filter:blur(22px) saturate(180%);-webkit-backdrop-filter:blur(22px) saturate(180%);
  border-bottom:1px solid {line} !important;box-shadow:{shadow} !important;border-radius:0 !important;}}
{V} > div[data-testid="stElementContainer"]:has(.vsn-mark){{display:none !important;}}
{V} [data-testid="stHorizontalBlock"]{{display:grid !important;grid-template-columns:minmax(190px,1fr) repeat(5,auto) auto 46px;align-items:center;gap:.2rem !important;
  flex-wrap:nowrap !important;width:100% !important;max-width:1240px;margin:0 auto;padding:0 1.5rem;}}
{V} [data-testid="stColumn"]{{width:auto !important;min-width:0 !important;max-width:100% !important;flex:none !important;}}
{V} [data-testid="stColumn"]:nth-child(7){{margin-left:.7rem;}}
html body .stApp .vsn-brand{{display:flex;align-items:center;gap:10px;font-family:'Sora',sans-serif;font-weight:800;font-size:1.2rem;letter-spacing:-.03em;color:{ink} !important;white-space:nowrap;}}
html body .stApp .vsn-brand i{{font-style:normal;background:linear-gradient(92deg,#2E6DB4,#10B981);-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;}}
html body .stApp .st-key-vsnav [data-testid="stMarkdownContainer"]{{margin:0 !important;}}
html body .stApp .st-key-vsnav .stButton > button{{position:relative;background:transparent !important;border:none !important;box-shadow:none !important;border-radius:999px !important;
  padding:.5rem 1rem !important;min-height:0 !important;height:auto !important;width:auto !important;transform:none !important;filter:none !important;transition:background .2s ease,color .2s ease !important;}}
html body .stApp .st-key-vsnav .stButton > button p{{color:{soft} !important;font-weight:700 !important;font-size:.92rem !important;margin:0;white-space:nowrap;}}
html body .stApp .st-key-vsnav .stButton > button:hover{{background:{pill} !important;}}
html body .stApp .st-key-vsnav .stButton > button:hover p{{color:{pillfg} !important;}}
{act_css}
html body .stApp .st-key-vsnav .st-key-ln_register button{{background:{teal} !important;padding:.58rem 1.35rem !important;box-shadow:0 8px 20px rgba(0,169,157,.30) !important;}}
html body .stApp .st-key-vsnav .st-key-ln_register button p{{color:{"#fff" if light else "#06201D"} !important;}}
html body .stApp .st-key-vsnav .st-key-ln_register button:hover{{background:{"#008F85" if light else "#5EEAD4"} !important;transform:translateY(-1px) !important;}}
html body .stApp .st-key-vsnav [data-testid="stPopover"]{{width:auto !important;}}
html body .stApp .st-key-vsnav [data-testid="stPopover"] > div > button, html body .stApp .st-key-vsnav [data-testid="stPopover"] button{{background:transparent !important;border:none !important;box-shadow:none !important;border-radius:999px !important;padding:.5rem 1rem !important;min-height:0 !important;height:auto !important;}}
html body .stApp .st-key-vsnav [data-testid="stPopover"] button:hover{{background:{pill} !important;}}
html body .stApp .st-key-vsnav [data-testid="stPopover"] button p{{color:{soft} !important;font-weight:700 !important;font-size:.92rem !important;margin:0;}}
html body .stApp .st-key-vsnav [data-testid="stPopover"] button:hover p{{color:{pillfg} !important;}}
html body .stApp .st-key-vsnav [data-testid="stPopover"] button svg, html body .stApp .st-key-vsnav [data-testid="stPopover"] button [data-testid="stIconMaterial"], html body .stApp .st-key-vsnav [data-testid="stPopover"] button span[aria-hidden="true"]{{display:none !important;}}
html body .stApp .st-key-vsnav [data-testid="stPopover"] button, html body .stApp .st-key-vsnav [data-testid="stPopover"] button > div{{width:auto !important;max-width:none !important;overflow:visible !important;}}
html body .stApp .st-key-vsnav [data-testid="stPopover"] button p{{overflow:visible !important;text-overflow:clip !important;white-space:nowrap !important;}}
[data-testid="stPopoverBody"]:has(.vsn-pp) .stButton button{{border-radius:999px !important;background:{teal} !important;border:none !important;min-height:46px;margin-top:.4rem;}}
[data-testid="stPopoverBody"]:has(.vsn-pp) .stButton button p{{color:{"#fff" if light else "#06201D"} !important;-webkit-text-fill-color:{"#fff" if light else "#06201D"} !important;font-weight:800 !important;}}
[data-testid="stPopoverBody"]:has(.vsn-pp) .stButton button:hover{{background:{"#008F85" if light else "#5EEAD4"} !important;}}
html body [data-testid="stPopoverBody"]:has(.vsn-pp){{background:{"#FFFFFF" if light else "#0F1A2E"} !important;border:1px solid {line} !important;width:min(760px,94vw) !important;max-width:94vw !important;border-radius:20px !important;padding:1.1rem !important;}}
.vsn-pp{{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:.7rem;}}
.vsn-pl{{border:1px solid {line};border-radius:16px;padding:.9rem .85rem;background:{hov};}}
.vsn-pl.hl{{border-color:{teal};box-shadow:0 0 0 1px {teal};}}
html body [data-testid="stPopoverBody"]:has(.vsn-pp) .vsn-pl b{{-webkit-text-fill-color:{ink} !important;color:{ink} !important;display:block;font-family:'Sora',sans-serif;font-size:1rem;color:{ink};}}
html body [data-testid="stPopoverBody"]:has(.vsn-pp) .vsn-pl em{{-webkit-text-fill-color:{soft} !important;color:{soft} !important;display:block;font-style:normal;font-size:.76rem;color:{soft};margin:.15rem 0 .5rem;line-height:1.4;}}
.vsn-pl ul{{list-style:none;margin:0;padding:0;display:grid;gap:.3rem;}}
html body [data-testid="stPopoverBody"]:has(.vsn-pp) .vsn-pl li{{-webkit-text-fill-color:{ink} !important;color:{ink} !important;font-size:.78rem;color:{ink};line-height:1.35;padding-left:1.1rem;position:relative;}}
.vsn-pl li::before{{content:"✓";position:absolute;left:0;color:{teal};font-weight:800;}}
html body [data-testid="stPopoverBody"]:has(.vsn-pp) .vsn-pl .pl{{-webkit-text-fill-color:{teal} !important;color:{teal} !important;margin-top:.5rem;font-size:.72rem;font-weight:800;color:{teal};}}
html body .vsn-pop{{color:#fff !important;-webkit-text-fill-color:#fff !important;display:inline-block;margin-left:6px;font-size:.62rem;font-weight:800;background:{teal};color:#fff;border-radius:999px;padding:1px 7px;vertical-align:middle;}}
html body .stApp .st-key-vsnav .st-key-ln_theme button{{width:40px !important;height:40px !important;padding:0 !important;justify-content:center;border:1px solid {line} !important;background:{hov} !important;}}
@media (max-width:900px){{
  html body .stApp div[data-testid="stMainBlockContainer"], html body .stApp section.main > div.block-container{{padding-top:7.2rem !important;}}
  {V}{{padding:.45rem 0 .5rem !important;}}
  {V} [data-testid="stHorizontalBlock"]{{grid-template-columns:repeat(5,minmax(0,1fr));padding:0 .7rem;row-gap:.3rem !important;}}
  {V} [data-testid="stColumn"]:nth-child(1){{grid-column:1 / 3;grid-row:1;}}
  {V} [data-testid="stColumn"]:nth-child(7){{grid-column:3 / 5;grid-row:1;margin-left:0;justify-self:end;}}
  {V} [data-testid="stColumn"]:nth-child(8){{grid-column:5;grid-row:1;justify-self:end;}}
  {V} [data-testid="stColumn"]:nth-child(2){{grid-column:1;grid-row:2;}}
  {V} [data-testid="stColumn"]:nth-child(3){{grid-column:2;grid-row:2;}}
  {V} [data-testid="stColumn"]:nth-child(4){{grid-column:3;grid-row:2;}}
  {V} [data-testid="stColumn"]:nth-child(5){{grid-column:4;grid-row:2;}}
  {V} [data-testid="stColumn"]:nth-child(6){{grid-column:5;grid-row:2;}}
  .vsn-pp{{grid-template-columns:repeat(2,minmax(0,1fr));}}
  html body .stApp .vsn-brand{{font-size:1.05rem;}}
  html body .stApp .st-key-vsnav .stButton > button{{width:100% !important;padding:.4rem .2rem !important;justify-content:center;}}
  html body .stApp .st-key-vsnav .stButton > button p, html body .stApp .st-key-vsnav [data-testid="stPopover"] button p{{font-size:.74rem !important;}}
  html body .stApp .st-key-vsnav [data-testid="stPopover"] button{{padding:.4rem .2rem !important;width:100% !important;justify-content:center;}}
  html body .stApp .st-key-vsnav .st-key-ln_register button{{width:auto !important;max-width:100% !important;padding:.5rem .7rem !important;white-space:nowrap !important;}}
  html body .stApp .st-key-vsnav .st-key-ln_register button p{{font-size:.74rem !important;white-space:nowrap !important;}}
  html body .stApp .vsn-brand i{{display:none;}}
  html body .stApp .st-key-vsnav .st-key-ln_theme{{width:auto !important;}}
  html body .stApp .st-key-vsnav .st-key-ln_theme button{{width:38px !important;height:38px !important;}}
}}
</style>""", unsafe_allow_html=True)


def _tarifs_menu() -> None:
    """Menu déroulant « Tarifs » : détail des 4 plans + accès à la page complète."""
    plans = [
        (T("plan_free"), T("tag_free"), None, ["ff1", "ff2", "ff3", "ff4"], False),
        (T("plan_basic"), T("tag_basic"), T("plus_free"), ["fb1", "fb2", "fb3", "fb5"], False),
        (T("plan_premium"), T("tag_premium"), T("plus_basic"), ["fp1", "fp3", "fp4", "fp5"], True),
        (T("plan_plus"), T("tag_plus"), T("plus_premium"), ["fx2", "fx4", "fx5", "fx8"], False),
    ]
    cells = ""
    for name, tag, plus, feats, hl in plans:
        li = "".join(f"<li>{_html.escape(str(T(k)))}</li>" for k in feats)
        pl = f'<div class="pl">{_html.escape(str(plus))}</div>' if plus else ""
        pop = f'<span class="vsn-pop">★ {_html.escape(str(T("popular")))}</span>' if hl else ""
        cells += (f'<div class="vsn-pl{" hl" if hl else ""}"><b>{_html.escape(str(name))}{pop}</b>'
                  f'<em>{_html.escape(str(tag))}</em><ul>{li}</ul>{pl}</div>')
    lab = "Tarifs" if st.session_state.get("cfg_lang", "fr") == "fr" else T("m_premium")
    try:
        pop_ctx = st.popover(lab, key="ln_tarifs")
    except TypeError:
        pop_ctx = st.popover(lab)
    with pop_ctx:
        st.markdown(f'<div class="vsn-pp">{cells}</div>', unsafe_allow_html=True)
        if st.button(f"{lab} →", key="ln_tarifs_all", type="primary", use_container_width=True):
            st.session_state.page = "premium"; st.rerun()


def render_navbar() -> None:
    """Barre de navigation publique fixe (visiteurs)."""
    try:
        box = st.container(key="vsnav")
    except TypeError:
        box = st.container()
    _css()
    with box:
        st.markdown('<div class="vsn-mark"></div>', unsafe_allow_html=True)
        b1, b2, b3, bt, b4, b5, b6, b7 = st.columns([2.2, 1, 1, 1, 1, 1.2, 1.6, .6])
        with b1:
            st.markdown(f'<div class="vsn-brand">{logo_html(32)}<span>VideoScribe<i> AI</i></span></div>', unsafe_allow_html=True)
        with b2:
            if st.button(T("home"), key="ln_home", use_container_width=True):
                st.session_state.page = "accueil"; st.rerun()
        with b3:
            if st.button(T("about"), key="ln_about", use_container_width=True):
                st.session_state.page = "about"; st.rerun()
        with bt:
            _tarifs_menu()
        with b4:
            if st.button(T("m_contact"), key="ln_contact", use_container_width=True):
                st.session_state.page = "contact"; st.rerun()
        with b5:
            if st.button(T("login"), key="ln_login", use_container_width=True):
                st.session_state.page = "login"; st.rerun()
        with b6:
            if st.button(f"{T('register')} →", key="ln_register", type="primary", use_container_width=True):
                st.session_state.page = "register"; st.rerun()
        with b7:
            if st.button("🌙" if st.session_state.theme == "light" else "☀️", key="ln_theme", use_container_width=True):
                _toggle_theme()

    # La barre du BAS (mobile) est rendue par app.py APRÈS le contenu de la page (voir _pnav) : évite son affichage en haut pendant le chargement.