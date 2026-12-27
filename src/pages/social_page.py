"""
Communauté : fil de résumés partagés (style X), amis, mes partages. Page « communaute ».

    from src.pages.social_page import render_social, render_share_button, render_social_admin
    render_social(user, tier)                               # page entière
    render_share_button(record, tier, user)                 # bouton « Partager » (analyse / historique)
    render_social_admin()                                   # onglet admin : signalements

Règles : rien d'emoji ni de HTML dans les libellés de st.button (icônes Material via `icon=`),
tout texte venant d'un utilisateur est échappé (html.escape) avant d'entrer dans du HTML.
"""

import html
from datetime import datetime
from typing import Any

import streamlit as st

from src import social as so  # type: ignore[import-not-found]
from src.ui.i18n_new import TN  # type: ignore[import-not-found]
from src.ui.widget_fix import apply_widget_fix  # type: ignore[import-not-found]

cp: Any
cpu: Any
try:  # Communauté+ (série, niveaux, groupes…) : l'appli reste fonctionnelle si le module manque
    from src import community_plus as cp  # type: ignore[import-not-found]
    from src.ui import community_plus_ui as cpu  # type: ignore[import-not-found]
except Exception:  # pragma: no cover
    cp = cpu = None

_E = html.escape

_ST = {  # petits pictogrammes de statut (HTML, hors boutons)
    "friend": '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>',
    "wait": '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>',
    "eye": '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/></svg>',
    "globe": '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><path d="M2 12h20"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/></svg>',
}

# ───────────── CSS (thème de l'app : couleurs héritées) ─────────────
_CSS = """
<style>
.st-key-so_wrap { max-width: 720px; margin: 0 auto; }
.st-key-so_wrap [class*="st-key-pc_"] { border-bottom: 1px solid rgba(128,128,128,.22); padding: .85rem .2rem .5rem; gap: .15rem !important; }
.st-key-so_wrap [class*="st-key-pc_"]:hover { background: rgba(128,128,128,.045); }
/* tout sauf l'en-tête est aligné sur le texte (à droite de l'avatar) */
.st-key-so_wrap [class*="st-key-pc_"] > [data-testid="stElementContainer"]:not(:first-child),
.st-key-so_wrap [class*="st-key-pc_"] > [data-testid="stExpander"],
.st-key-so_wrap [class*="st-key-pc_"] > [data-testid="stHorizontalBlock"],
.st-key-so_wrap [class*="st-key-pc_"] > [data-testid="stForm"] { margin-left: 54px; width: calc(100% - 54px); box-sizing: border-box; }
.vsx-head { position: relative; padding-left: 54px; min-height: 44px; }
.vsx-av { position: absolute; left: 0; top: 2px; width: 44px; height: 44px; border-radius: 50%; overflow: hidden; display:flex; align-items:center; justify-content:center;
  background: linear-gradient(135deg,#2E6DB4,#34D399); color:#fff; font-weight:800; font-size:.95rem; }
.vsx-av img { width:100%; height:100%; object-fit:cover; }
.vsx-meta { font-size:.92rem; line-height:1.25; color: var(--vsx-ink); display:flex; align-items:center; gap:2px; flex-wrap:wrap; }
.vsx-title, .vsx-note, .vsx-meta b, .vsx-cm .t, .vsx-cm .t b { color: var(--vsx-ink) !important; -webkit-text-fill-color: var(--vsx-ink) !important; opacity:1 !important; }
.vsx-note, .vsx-title { filter:none !important; }
.vsx-plan { display:inline-block; margin-left:6px; padding:1px 8px; border-radius:999px; font-size:.68rem; font-weight:800; letter-spacing:.02em; color:#fff; line-height:1.5; }
.vsx-plan.t1 { background:#3B82F6; } .vsx-plan.t2 { background:#8B5CF6; } .vsx-plan.t3 { background:linear-gradient(135deg,#F59E0B,#EF4444); }
.st-key-so_wrap { color: var(--vsx-ink); }
.vsx-meta span, .vsx-cm .t span, .vsx-page-sub, .vsx-status, .vsx-views, .vsx-handle, .vsx-pmeta, .vsx-pstat span { color: var(--vsx-mut) !important; -webkit-text-fill-color: var(--vsx-mut) !important; opacity:1 !important; }
.st-key-so_wrap [data-testid="stCaptionContainer"], .st-key-so_wrap [data-testid="stCaptionContainer"] * { color: var(--vsx-mut) !important; opacity:1 !important; }
.st-key-so_wrap [class*="st-key-pa_"] button { color: var(--vsx-mut) !important; opacity:1 !important; }
.st-key-so_wrap [class*="st-key-pa_"] button p, .st-key-so_wrap [class*="st-key-pa_"] button span { color: inherit !important; }
.vsx-pb { display:inline-flex; align-items:center; margin-left:6px; vertical-align:middle; }
.st-key-so_wrap [class*="st-key-pfl_"] { position:absolute; left:0; top:0; width:calc(100% - 150px) !important; height:46px; z-index:3; }
.st-key-so_wrap [class*="st-key-pfl_"] *, .st-key-so_wrap [class*="st-key-pfl_"] button, .st-key-so_wrap [class*="st-key-pfl_"] button:hover, .st-key-so_wrap [class*="st-key-pfl_"] button:focus, .st-key-so_wrap [class*="st-key-pfl_"] button:active {
   width:100% !important; height:46px !important; min-height:46px !important; opacity:0 !important; cursor:pointer; padding:0 !important; background:transparent !important; background-image:none !important; border:0 !important; box-shadow:none !important; transform:none !important; outline:none !important; }
.st-key-so_wrap [class*="st-key-pfl_"] button::before, .st-key-so_wrap [class*="st-key-pfl_"] button::after { content:none !important; }
.st-key-so_wrap [class*="st-key-pc_"]:has([class*="st-key-pfl_"]:hover) .vsx-meta b { text-decoration:underline; text-underline-offset:2px; }
.st-key-so_wrap [class*="st-key-pc_"]:has([class*="st-key-pfl_"]:hover) .vsx-av { filter:brightness(.92); }
/* onglets, boutons « retour » / « mon profil » : sobres, lisibles en clair comme en sombre */
.st-key-so_wrap [data-baseweb="tab-list"] button[role="tab"] { background:transparent !important; box-shadow:none !important; border-radius:0 !important; color:var(--vsx-mut) !important; font-weight:700; }
.st-key-so_wrap [data-baseweb="tab-list"] button[role="tab"] p { color:inherit !important; -webkit-text-fill-color:currentColor !important; }
.st-key-so_wrap [data-baseweb="tab-list"] button[role="tab"][aria-selected="true"] { color:var(--vsx-ink) !important; }
.st-key-so_wrap [data-baseweb="tab-list"] button[role="tab"]:hover { color:var(--vsx-ink) !important; background:rgba(128,128,128,.10) !important; }
.st-key-so_wrap .st-key-so_myprof button, .st-key-so_wrap .st-key-pf_back button { background:transparent !important; background-image:none !important; box-shadow:none !important; color:var(--vsx-ink) !important; border:1px solid rgba(128,128,128,.35) !important; border-radius:999px !important; min-height:2.2rem !important; padding:.1rem .95rem !important; width:auto !important; }
.st-key-so_wrap .st-key-so_myprof button p, .st-key-so_wrap .st-key-pf_back button p, .st-key-so_wrap .st-key-so_myprof button span, .st-key-so_wrap .st-key-pf_back button span { color:var(--vsx-ink) !important; -webkit-text-fill-color:var(--vsx-ink) !important; }
.st-key-so_wrap .st-key-so_myprof button:hover, .st-key-so_wrap .st-key-pf_back button:hover { background:rgba(128,128,128,.12) !important; transform:none !important; }
.st-key-so_wrap .st-key-so_myprof { display:flex; justify-content:flex-end; }
/* profil public */
.vsx-cover { height:120px; border-radius:16px 16px 0 0; background: linear-gradient(135deg, var(--vsx-acc), color-mix(in srgb, var(--vsx-acc) 45%, #0F1A2E)); }
.vsx-phead { position:relative; padding:0 1rem 1rem; border:1px solid rgba(128,128,128,.22); border-top:0; border-radius:0 0 16px 16px; }
.vsx-pav { width:96px; height:96px; border-radius:50%; margin-top:-48px; border:4px solid var(--vsx-bg); overflow:hidden; background:linear-gradient(135deg,#2E6DB4,#14B8A6); color:#fff; display:flex; align-items:center; justify-content:center; font-weight:800; font-size:1.9rem; }
.vsx-pav img { width:100%; height:100%; object-fit:cover; }
.vsx-pname { font-size:1.35rem; font-weight:800; margin-top:.45rem; display:flex; align-items:center; flex-wrap:wrap; gap:2px; color:var(--vsx-ink); }
.vsx-handle { font-size:.92rem; }
.vsx-pbio { margin:.6rem 0 .4rem; font-size:.97rem; line-height:1.45; color:var(--vsx-ink); white-space:pre-wrap; }
.vsx-pmeta { display:flex; flex-wrap:wrap; gap:.9rem; font-size:.88rem; align-items:center; }
.vsx-pmeta svg { vertical-align:-3px; margin-right:4px; }
.vsx-pmeta a { color:#1D9BF0 !important; -webkit-text-fill-color:#1D9BF0 !important; text-decoration:none; }
.vsx-pstats { display:flex; flex-wrap:wrap; gap:1.2rem; margin-top:.7rem; }
.vsx-pstat { font-size:.95rem; color:var(--vsx-ink); } .vsx-pstat b { font-weight:800; margin-right:4px; }
.st-key-so_wrap [class*="st-key-cx_"] { margin-left:44px; gap:.1rem !important; flex-wrap:nowrap !important; align-items:center !important; width:calc(100% - 44px) !important; }
.st-key-so_wrap [class*="st-key-cx_"] > * { flex:0 0 auto !important; width:auto !important; min-width:0 !important; }
.st-key-so_wrap [class*="st-key-cx_"] button { color:var(--vsx-mut) !important; padding:.05rem .45rem !important; min-height:1.8rem !important; border-radius:999px !important; opacity:.8; }
.st-key-so_wrap [class*="st-key-cx_"] button p, .st-key-so_wrap [class*="st-key-cx_"] button span { color:inherit !important; font-size:.8rem; }
.st-key-so_wrap [class*="st-key-cx_"] button:hover { opacity:1; background:rgba(29,155,240,.12) !important; color:#1D9BF0 !important; }
.st-key-so_wrap [class*="st-key-cl_on_"] button, .st-key-so_wrap [class*="st-key-cl_on_"] button * { color:#F91880 !important; opacity:1; }
.st-key-so_wrap [class*="st-key-cl_off_"] button:hover { background:rgba(249,24,128,.12) !important; color:#F91880 !important; }
.st-key-so_wrap [class*="st-key-cx_"] [data-testid="stElementContainer"] { margin:0 !important; }
.st-key-so_wrap [class*="st-key-rpl_"] { margin-left:34px; width:calc(100% - 34px) !important; padding-left:.6rem; border-left:2px solid rgba(128,128,128,.25); }
.st-key-so_wrap [class*="st-key-rpl_"] [class*="st-key-cx_"] { margin-left:44px; }
.vsx-rto { font-size:.74rem; color:var(--vsx-mut); font-weight:600; }
@media (max-width: 768px) { .st-key-so_wrap [class*="st-key-cx_"] { margin-left:0; width:100% !important; } .st-key-so_wrap [class*="st-key-rpl_"] { margin-left:12px; } .st-key-so_wrap [class*="st-key-rb_"] button p { display:none; } }
.st-key-so_wrap [class*="st-key-pt_"] { position:absolute; left:54px; top:46px; width:calc(100% - 54px) !important; height:52px; z-index:3; }
.st-key-so_wrap [data-testid="stLayoutWrapper"]:has(> [class*="st-key-pfl_"]), .st-key-so_wrap [data-testid="stLayoutWrapper"]:has(> [class*="st-key-fw_"]), .st-key-so_wrap [data-testid="stLayoutWrapper"]:has(> [class*="st-key-pt_"]) { height:0 !important; min-height:0 !important; margin:0 !important; padding:0 !important; overflow:visible; }
.st-key-so_wrap [data-testid="stLayoutWrapper"]:has(> [class*="st-key-pt_"]) { height:0 !important; min-height:0 !important; margin:0 !important; padding:0 !important; overflow:visible; }
.st-key-so_wrap [class*="st-key-pb_"] { position:relative; }
.st-key-so_wrap [class*="st-key-pbo_"] { position:absolute; inset:0; z-index:3; }
.st-key-so_wrap [class*="st-key-pt_"] *, .st-key-so_wrap [class*="st-key-pt_"] button, .st-key-so_wrap [class*="st-key-pb_"] button, .st-key-so_wrap [class*="st-key-pb_"] button:hover, .st-key-so_wrap [class*="st-key-pb_"] button:focus, .st-key-so_wrap [class*="st-key-pb_"] button:active {
   position:absolute !important; inset:0; width:100% !important; height:100% !important; min-height:0 !important; opacity:0 !important; cursor:pointer; padding:0 !important; background:transparent !important; border:0 !important; box-shadow:none !important; transform:none !important; outline:none !important; margin:0 !important; }
.st-key-so_wrap [class*="st-key-pb_"] [data-testid="stElementContainer"]:has(button) { position:absolute !important; inset:0; width:100% !important; height:100% !important; z-index:5; margin:0 !important; }
.st-key-so_wrap [class*="st-key-pb_"] [data-testid="stButton"], .st-key-so_wrap [class*="st-key-pb_"] [data-testid="stButton"] > div { width:100% !important; height:100% !important; }
.st-key-so_wrap [data-testid="stLayoutWrapper"]:has(> [class*="st-key-rbar_"]), .st-key-so_wrap [class*="st-key-rbar_"] { position:sticky; bottom:14px; z-index:60; }
.st-key-so_wrap [class*="st-key-rbar_"] [data-testid="stHorizontalBlock"] { flex-wrap:nowrap !important; align-items:center; gap:.4rem !important; }
.st-key-so_wrap [class*="st-key-rbar_"] [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:first-child { flex:1 1 auto !important; min-width:0 !important; width:auto !important; }
.st-key-so_wrap [class*="st-key-rbar_"] [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:last-child { flex:0 0 auto !important; min-width:0 !important; width:auto !important; }
.st-key-so_wrap [class*="st-key-rbar_"] { background:var(--vsx-bg); border:1px solid rgba(128,128,128,.32); border-radius:22px; padding:.55rem .9rem .25rem !important; box-shadow:0 10px 30px rgba(0,0,0,.18); margin-top:.8rem; }
@media (max-width: 768px) {
  .st-key-so_wrap [class*="st-key-pt_"] { left:0; width:100% !important; }
  .st-key-so_wrap [data-testid="stLayoutWrapper"]:has(> [class*="st-key-rbar_"]), .st-key-so_wrap [class*="st-key-rbar_"] { bottom:104px; }
}
.st-key-so_wrap [class*="st-key-pr_"] { position:relative; }
.st-key-so_wrap [class*="st-key-pr_"] .vsx-prow { display:flex; align-items:center; gap:.6rem; min-height:38px; }
.st-key-so_wrap [class*="st-key-pr_"] .vsx-prow .vsx-av { position:static !important; width:34px; height:34px; flex:none; font-size:.78rem; }
.st-key-so_wrap [class*="st-key-pr_"] .vsx-prow b { color:var(--vsx-ink); font-size:1rem; font-weight:800; }
.st-key-so_wrap [class*="st-key-pr_"] .vsx-prow em { font-style:normal; opacity:.65; font-size:.85rem; }
.st-key-so_wrap [class*="st-key-pn_"] { position:absolute; left:0; top:0; width:calc(100% - 60px) !important; height:100%; z-index:3; }
.st-key-so_wrap [class*="st-key-pn_"] *, .st-key-so_wrap [class*="st-key-pn_"] button { position:absolute !important; inset:0; width:100% !important; height:100% !important; opacity:0 !important; background:transparent !important; border:none !important; box-shadow:none !important; cursor:pointer; margin:0 !important; padding:0 !important; }
.st-key-so_wrap [class*="st-key-pr_"]:has([class*="st-key-pn_"]:hover) .vsx-prow b { text-decoration:underline; text-underline-offset:2px; }
.st-key-so_wrap .st-key-pf_card { position:relative; }
.st-key-so_wrap .st-key-pf_act { position:absolute; right:1rem; top:132px; width:auto !important; z-index:4; }
.st-key-so_wrap .st-key-pf_act button { border-radius:999px !important; font-weight:700; padding:.15rem 1.1rem !important; background:var(--vsx-ink) !important; border:1px solid var(--vsx-ink) !important; }
.st-key-so_wrap .st-key-pf_act button p { color:var(--vsx-bg) !important; }
.st-key-so_wrap .st-key-pf_act button:disabled { background:transparent !important; border-color:rgba(128,128,128,.5) !important; }
.st-key-so_wrap .st-key-pf_act button:disabled p { color:var(--vsx-mut) !important; }
.vsx-views { display:inline-flex; align-items:center; gap:5px; font-size:.82rem; opacity:.65; margin-left:auto; padding-right:.2rem; color:var(--vsx-ink); }
.st-key-so_wrap [class*="st-key-fw_"] { position:absolute; right:.3rem; top:.75rem; width:auto !important; z-index:2; }
.st-key-so_wrap [class*="st-key-fw_"] button { border-radius:999px !important; padding:.1rem .85rem !important; min-height:1.9rem !important; font-weight:700; border:1px solid var(--vsx-ink) !important; background: var(--vsx-ink) !important; }
.st-key-so_wrap [class*="st-key-fw_"] button p, .st-key-so_wrap [class*="st-key-fw_"] button span { color: var(--vsx-bg) !important; font-size:.85rem; }
.st-key-so_wrap [class*="st-key-fw_"].is-done button { background:transparent !important; border-color:rgba(128,128,128,.5) !important; }
.st-key-so_wrap [class*="st-key-fw_"].is-done button p { color: var(--vsx-ink) !important; }
.st-key-so_wrap [class*="st-key-pc_"] { position: relative; }
.st-key-so_wrap [class*="st-key-pa_"] > [class*="st-key-vw_"] { margin-left:auto !important; }
.st-key-so_wrap [class*="st-key-pa_"] { justify-content: flex-start !important; }
.vsx-meta b { font-weight:800; }
.vsx-meta span { opacity:.6; font-weight:400; margin-left:6px; font-size:.85rem; }
.vsx-title { font-weight:700; font-size:1rem; margin:3px 0 2px; line-height:1.35; }
.vsx-tags { font-size:.88rem; color:#1D9BF0; margin-top:2px; }
.vsx-tags i { font-style:normal; margin-right:9px; }
.vsx-note { font-size:.92rem; line-height:1.5; margin:.15rem 0; }
.vsx-tags { margin-bottom:.35rem; }
.st-key-so_wrap [class*="st-key-pc_"] > * { flex-shrink: 0 !important; }
.st-key-so_wrap [class*="st-key-pc_"] [data-testid="stMarkdown"], .st-key-so_wrap [class*="st-key-pc_"] [data-testid="stElementContainer"], .st-key-so_wrap [class*="st-key-pc_"] [data-testid="stMarkdownContainer"] { height: auto !important; min-height: 0 !important; max-height:none !important; overflow: visible !important; }
.st-key-so_wrap [class*="st-key-pc_"] [data-testid="stMarkdown"] > div { height: auto !important; min-height: 0 !important; flex-shrink: 0 !important; }
.st-key-so_wrap [class*="st-key-pc_"] > [data-testid="stLayoutWrapper"] { margin-top: 1rem; margin-left: 54px; width: calc(100% - 54px); box-sizing: border-box; }
.st-key-so_wrap [class*="st-key-pc_"] > [data-testid="stLayoutWrapper"] [data-testid="stExpander"] { margin-left:0; width:100%; }
.st-key-so_wrap [class*="st-key-pa_"] { margin-left:0 !important; width:100% !important; }
.st-key-so_wrap [class*="st-key-pa_"] > * { flex: 0 0 auto !important; width: auto !important; min-width: 0 !important; }
.st-key-so_wrap [class*="st-key-pa_"] > :nth-last-child(-n+2):not([class*="st-key-cm_"]):not([class*="st-key-lk"]) { }
.vsx-note::before { content:"•"; margin-right:7px; opacity:.55; }
.vsx-cm { display:flex; gap:10px; padding:.55rem 0; border-top:1px solid rgba(128,128,128,.16); }
.vsx-cm .vsx-av { position:static; width:30px; height:30px; flex:none; font-size:.72rem; }
.vsx-cm .t { flex:1; min-width:0; font-size:.88rem; line-height:1.4; }
.vsx-cm .t b { font-weight:700; } .vsx-cm .t span { opacity:.55; font-size:.78rem; margin-left:6px; }
.vsx-status { display:inline-flex; align-items:center; gap:6px; font-size:.85rem; opacity:.75; }
.vsx-page-title { font-size:1.6rem; font-weight:800; margin-bottom:.1rem; }
.vsx-page-sub { opacity:.7; font-size:.92rem; margin-bottom:.6rem; }
/* barre d'actions : boutons « tertiaires » discrets, alignés à gauche comme sur X */
.st-key-so_wrap [class*="st-key-pa_"] { gap: .35rem !important; flex-wrap: nowrap !important; align-items:center; justify-content:flex-start !important; margin-left:54px; width:calc(100% - 54px); }
.st-key-so_wrap [class*="st-key-lkon_"], .st-key-so_wrap [class*="st-key-lkoff_"], .st-key-so_wrap [class*="st-key-rp_"], .st-key-so_wrap [class*="st-key-rm_"] { flex: 0 0 auto !important; width: auto !important; }
.st-key-so_wrap [class*="st-key-pa_"] button { padding: .15rem .55rem !important; min-height: 2rem !important; border-radius: 999px !important; opacity: .72; }
.st-key-so_wrap [class*="st-key-pa_"] button:hover { opacity: 1; background: rgba(29,155,240,.12) !important; color:#1D9BF0 !important; }
.st-key-so_wrap [class*="st-key-lkon_"] button { color:#F91880 !important; opacity:1; }
.st-key-so_wrap [class*="st-key-lkon_"] button:hover { background: rgba(249,24,128,.12) !important; color:#F91880 !important; }
.st-key-so_wrap [class*="st-key-lkoff_"] button:hover { background: rgba(249,24,128,.12) !important; color:#F91880 !important; }
.st-key-so_wrap [class*="st-key-rp_"] button:hover, .st-key-so_wrap [class*="st-key-rm_"] button:hover { background: rgba(244,33,46,.12) !important; color:#F4212E !important; }
.st-key-so_wrap [class*="st-key-pa_"] [data-testid="stElementContainer"] { width:auto !important; flex:0 0 auto !important; }
.st-key-so_wrap .st-key-pa_spacer { flex:1 1 auto !important; }
.st-key-so_wrap [class*="st-key-pa_"], .st-key-so_wrap [class*="st-key-pa_"][data-testid="stHorizontalBlock"] { display:flex !important; flex-direction: row !important; flex-wrap: nowrap !important; }
@media (max-width: 768px) {
  .st-key-so_wrap [class*="st-key-pc_"] > [data-testid="stElementContainer"]:not(:first-child),
  .st-key-so_wrap [class*="st-key-pc_"] > [data-testid="stExpander"],
  .st-key-so_wrap [class*="st-key-pc_"] > [data-testid="stHorizontalBlock"],
  .st-key-so_wrap [class*="st-key-pc_"] > [data-testid="stForm"] { margin-left: 0; width: 100%; }
  .st-key-so_wrap [class*="st-key-pc_"] > [data-testid="stLayoutWrapper"] { margin-top:1rem; margin-left:0; width:100%; }
  .st-key-so_wrap [class*="st-key-pa_"] { margin-left: 0; width: 100%; justify-content: space-between !important; }
}

/* Icônes de la barre d'actions : plus grandes et plus faciles à toucher */
.st-key-so_wrap [class*="st-key-pa_"] [data-testid="stIconMaterial"],
.st-key-so_wrap [class*="st-key-pa_"] button svg { font-size:1.7rem !important; width:1.7rem !important; height:1.7rem !important; }
.st-key-so_wrap [class*="st-key-pa_"] button { min-height:2.6rem !important; padding:.2rem .7rem !important; gap:.35rem !important; }
.st-key-so_wrap [class*="st-key-pa_"] button p { font-size:1.02rem !important; font-weight:600 !important; }
.st-key-so_wrap [class*="st-key-tools_"] [data-testid="stPopover"] button { min-height:2.6rem !important; padding:.2rem .6rem !important; }
.st-key-so_wrap [class*="st-key-tools_"] [data-testid="stIconMaterial"] { font-size:1.7rem !important; width:1.7rem !important; height:1.7rem !important; }
.st-key-so_wrap .vsx-views { font-size:.95rem; }
/* Commentaires : j'aime / répondre / merci / supprimer toujours sur UNE ligne (jamais empilés), même sur mobile */
html body .stApp [class*="st-key-cx_"], html body .stApp [class*="st-key-cx_"][data-testid="stHorizontalBlock"] { display:flex !important; flex-direction:row !important; flex-wrap:nowrap !important; align-items:center !important; justify-content:flex-start !important; gap:.15rem !important; margin-left:44px; width:calc(100% - 44px) !important; }
html body .stApp [class*="st-key-cx_"] > *, html body .stApp [class*="st-key-cx_"] [data-testid="stElementContainer"] { flex:0 0 auto !important; width:auto !important; min-width:0 !important; margin:0 !important; }
html body .stApp [class*="st-key-cx_"] .stButton > button { background:transparent !important; background-image:none !important; border:0 !important; box-shadow:none !important; min-height:2.3rem !important; padding:.15rem .6rem !important; border-radius:999px !important; color:var(--vsx-mut) !important; width:auto !important; }
html body .stApp [class*="st-key-cx_"] .stButton > button p { display:inline !important; margin:0 !important; font-size:.88rem !important; font-weight:600 !important; color:inherit !important; }
html body .stApp [class*="st-key-cx_"] .stButton > button [data-testid="stIconMaterial"] { font-size:1.35rem !important; width:1.35rem !important; height:1.35rem !important; }
html body .stApp [class*="st-key-cl_on_"] .stButton > button, html body .stApp [class*="st-key-cl_on_"] .stButton > button * { color:#F91880 !important; }
html body .stApp [class*="st-key-cx_"] .stButton > button:hover { background:rgba(29,155,240,.12) !important; color:#1D9BF0 !important; }
html body .stApp [class*="st-key-cl_off_"] .stButton > button:hover { background:rgba(249,24,128,.12) !important; color:#F91880 !important; }
@media (max-width: 768px) { html body .stApp [class*="st-key-cx_"] { margin-left:0 !important; width:100% !important; } }
/* Sujets suivis / tendances : une seule rangée qui défile horizontalement (barre de défilement visible) */
html body .stApp .st-key-tg_row, html body .stApp .st-key-utg_row, html body .stApp .st-key-tg_row[data-testid="stHorizontalBlock"], html body .stApp .st-key-utg_row[data-testid="stHorizontalBlock"] {
  display:flex !important; flex-direction:row !important; flex-wrap:nowrap !important; align-items:center !important; justify-content:flex-start !important; gap:.5rem !important;
  overflow-x:auto !important; overflow-y:hidden !important; width:100% !important; padding:.2rem .1rem .65rem !important; scrollbar-width:thin; scrollbar-color:rgba(120,140,170,.55) transparent; -webkit-overflow-scrolling:touch; }
html body .stApp .st-key-tg_row::-webkit-scrollbar, html body .stApp .st-key-utg_row::-webkit-scrollbar { height:6px; }
html body .stApp .st-key-tg_row::-webkit-scrollbar-thumb, html body .stApp .st-key-utg_row::-webkit-scrollbar-thumb { background:rgba(120,140,170,.55); border-radius:99px; }
html body .stApp .st-key-tg_row > *, html body .stApp .st-key-utg_row > *, html body .stApp .st-key-tg_row [data-testid="stElementContainer"], html body .stApp .st-key-utg_row [data-testid="stElementContainer"] { flex:0 0 auto !important; width:auto !important; min-width:0 !important; }
html body .stApp .st-key-tg_row .stButton > button, html body .stApp .st-key-utg_row .stButton > button { white-space:nowrap !important; width:auto !important; min-height:2.3rem !important; padding:.2rem .9rem !important; border-radius:999px !important; font-size:.88rem !important; }
html body .stApp .st-key-tg_row .stButton > button p, html body .stApp .st-key-utg_row .stButton > button p { white-space:nowrap !important; margin:0 !important; }
@media (max-width: 640px) {
  .st-key-so_wrap [class*="st-key-pa_"] [data-testid="stIconMaterial"], .st-key-so_wrap [class*="st-key-tools_"] [data-testid="stIconMaterial"] { font-size:1.7rem !important; width:1.7rem !important; height:1.7rem !important; }
  .st-key-so_wrap [class*="st-key-pa_"] button, .st-key-so_wrap [class*="st-key-tools_"] [data-testid="stPopover"] button { padding:.2rem .3rem !important; min-height:2.8rem !important; }
  .st-key-so_wrap [class*="st-key-pa_"] .vsx-views { font-size:.85rem; }
  .st-key-so_wrap [class*="st-key-pa_"] button p { font-size:1rem !important; }
}
</style>
"""


# ───────────── utilitaires ─────────────
def _initials(name: str) -> str:
    parts = [p for p in str(name or "").replace("_", " ").split() if p]
    if not parts:
        return "?"
    return (parts[0][0] + (parts[-1][0] if len(parts) > 1 else "")).upper()


@st.cache_data(ttl=300, show_spinner=False)
def _avatar_src(name: str) -> str:
    """Photo de profil de l'auteur (data-URL) si elle existe, sinon chaîne vide."""
    try:
        from src.ui.fast import get_avatar_b64  # type: ignore[import-not-found]
        v = get_avatar_b64(name)
        return v if isinstance(v, str) and v.startswith("data:image") else ""
    except Exception:
        return ""


@st.cache_data(ttl=300, show_spinner=False)
def _tier_of(name: str) -> int:
    """Niveau de forfait d'un membre (0 gratuit · 1 basique · 2 premium · 3 premium+), identique à la logique de la page Profil :
    un admin compte comme Premium+, sinon on lit son forfait actif (expiration comprise)."""
    try:
        from src.ui.fast import get_plan, list_users  # type: ignore[import-not-found]
        if str((list_users().get(name) or {}).get("role", "")).lower() == "admin":
            return 3
        return {"free": 0, "basique": 1, "premium": 2, "premium_plus": 3}.get(str(get_plan(name)), 0)
    except Exception:
        pass
    try:
        from src.ui.fast import get_tier  # type: ignore[import-not-found]
        return int(get_tier(name) or 0)
    except Exception:
        return 0


def _plan_badge(name: str, size: int = 18) -> str:
    """Badge du plan de l'utilisateur : le même que dans le menu / le profil (src.ui.usermenu.plan_badge)."""
    t = _tier_of(name)
    try:
        from src.ui.usermenu import plan_badge  # type: ignore[import-not-found]
        b = plan_badge(t, size)
        if b:
            return f'<span class="vsx-pb">{b}</span>'
    except Exception:
        pass
    lab = {1: "Basic", 2: "Premium", 3: "Premium+"}.get(t)
    return f'<span class="vsx-plan t{t}">{lab}</span>' if lab else ""


def _lvl(name: str) -> str:
    try:
        return cpu.level_pill(name) if cpu else ""
    except Exception:
        return ""


_IC_REMIX = '<svg viewBox="0 0 24 24" width="13" height="13" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="6" cy="6" r="2.5"/><circle cx="18" cy="6" r="2.5"/><circle cx="12" cy="19" r="2.5"/><path d="M6 8.5v1a3 3 0 0 0 3 3h6a3 3 0 0 0 3-3v-1M12 12.5v4"/></svg>'
_IC_GRP = '<svg viewBox="0 0 24 24" width="13" height="13" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="9" cy="8" r="3.2"/><path d="M3 20c0-3.3 2.7-5.5 6-5.5s6 2.2 6 5.5M16 5a3 3 0 0 1 0 6M21 20c0-2.4-1.3-4.2-3.2-5"/></svg>'


def _origin_line(p: dict) -> str:
    """Ligne « Remix de @x » et pastille du groupe (tout est échappé)."""
    out = []
    if p.get("remix_author"):
        out.append(f'<span class="vsx-remix">{_IC_REMIX}{_E(TN("n_cp_remix_of", name=p["remix_author"]))}</span>')
    if p.get("group") and cp is not None:
        try:
            g = cp.get_group(p["group"])
            if g:
                out.append(f'<span class="vsx-grp">{_IC_GRP}{_E(TN("n_cp_in_group", name=g["name"]))}</span>')
        except Exception:
            pass
    return f'<div>{"".join(out)}</div>' if out else ""


def _avatar(name: str, cls: str = "vsx-av") -> str:
    src = _avatar_src(name)
    inner = f'<img src="{_E(src, quote=True)}" alt=""/>' if src else _E(_initials(name))
    return f'<div class="{cls}">{inner}</div>'


def _ago(iso: str) -> str:
    """7 min · 7 h · 3 j (puis la date). Format court, comme sur X."""
    try:
        d = datetime.fromisoformat(iso)
        s = (datetime.now() - d).total_seconds()
        en = st.session_state.get("cfg_lang", "fr") != "fr"
        if s < 60:
            return TN("n_so_now")
        if s < 3600:
            return f"{int(s // 60)} min"
        if s < 86400:
            return f"{int(s // 3600)} h"
        if s < 7 * 86400:
            return f"{int(s // 86400)} {'d' if en else 'j'}"
        return iso[:10]
    except Exception:
        return iso[:10]


def _save_to_history(user: str, p: dict) -> bool:
    rec = {"video_id": p["video_id"], "title": p["title"], "lang": p.get("lang", "unknown"), "notes": p["notes"],
           "keywords": so.post_tags(p), "questions": [], "total_words": 0, "num_chunks": 0, "processing_time": 0}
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
    groups = {}
    if cp is not None:
        try:
            groups = {g["id"]: g["name"] for g in cp.my_groups(user)}
        except Exception:
            groups = {}
    free = [d for d in [""] + list(groups) if not so.is_shared(user, vid, d)]
    if not free:
        st.markdown(f'<span class="vsx-status">{_ST["globe"]} {_E(TN("n_so_is_shared"))}</span>', unsafe_allow_html=True)
        return
    dest = free[0]
    if len(free) > 1 or (free[0] != "" and groups):
        dest = st.selectbox(TN("n_cp_share_where"), free, key=k + "_dst",
                            format_func=lambda d: TN("n_cp_share_public") if d == "" else groups.get(d, d))
    if st.button(TN("n_so_share"), key=k, use_container_width=True, icon=":material/public:" if not dest else ":material/groups:"):
        ok, code = so.share_post(user, tier, record, group=dest) if dest else so.share_post(user, tier, record)
        (st.success if ok else st.warning)(TN("n_cp_share_nogroup") if code == "nogroup" else _share_msg(code))
        if ok:
            st.rerun()


# ───────────── carte d'un résumé (style X) ─────────────
def _post_card(p: dict, user: str, ctx: str, detail: bool = False) -> None:
    pid = p["id"]
    k = f"{ctx}_{pid}"
    mine = p["author"] == user
    liked = user in p["likes"]
    tags = so.post_tags(p)
    if ctx in ("f", "d"):
        try:
            so.add_view(user, pid)
        except Exception:
            pass
    with st.container(key=f"pc_{k}"):
        head = (f'<div class="vsx-head">{_avatar(p["author"])}'
                f'<div class="vsx-meta"><b>{_E(p["author"])}</b>{_plan_badge(p["author"])}{_lvl(p["author"])}<span>· {_E(_ago(p["created"]))}</span></div>'
                f'<div class="vsx-title">{_E(p["title"] or p["video_id"])}</div>'
                + _origin_line(p)
                + ('<div class="vsx-tags">' + "".join(f"<i>#{_E(t)}</i>" for t in tags) + "</div>" if tags else "")
                + "</div>")
        st.markdown(head, unsafe_allow_html=True)
        with st.container(key=f"pfl_{k}"):
            if st.button(" ", key=f"pflb_{k}"):
                st.session_state["so_profile"] = p["author"]
                st.rerun()
        if not detail:
            with st.container(key=f"pt_{k}"):          # le titre ouvre le post
                if st.button(" ", key=f"ptb_{k}"):
                    _open_post(pid)
        if not mine:
            _rel = so.relation(user, p["author"])
            if _rel in ("none", "incoming"):
                with st.container(key=f"fw_{k}"):
                    if st.button(TN("n_so_follow"), key=f"fwb_{k}", help=TN("n_so_add")):
                        (so.accept if _rel == "incoming" and hasattr(so, "accept") else so.send_request)(user, p["author"])
                        st.toast(TN("n_so_now_friends", name=p["author"]) if _rel == "incoming" else TN("n_so_req_sent"))
                        st.rerun()
            elif _rel == "outgoing":
                with st.container(key=f"fw_{k}"):
                    st.button(TN("n_so_pending"), key=f"fwb_{k}", disabled=True)
        _shown = p["notes"] if detail else p["notes"][:3]
        with st.container(key=f"pb_{k}"):               # le texte ouvre le post
            st.markdown("".join(f'<div class="vsx-note">{_E(n)}</div>' for n in _shown), unsafe_allow_html=True)
            if not detail:
                if st.button(" ", key=f"pbo_{k}"):
                    _open_post(pid)
        if len(p["notes"]) > 3 and not detail:
            with st.expander(TN("n_so_more", n=len(p["notes"]) - 3)):
                st.markdown("".join(f'<div class="vsx-note">{_E(n)}</div>' for n in p["notes"][3:]), unsafe_allow_html=True)

        if cpu:
            _rx = cpu.reactions_line(p, user)
            if _rx:
                st.markdown(_rx, unsafe_allow_html=True)

        # barre d'actions : icône + compteur, discrets
        show_key = f"show_cm_{k}"
        with st.container(horizontal=True, key=f"pa_{k}"):
            if st.button(str(len(p["comments"])), key=f"cm_{k}", help=TN("n_so_comment_ph"), type="tertiary", icon=":material/chat_bubble_outline:",
                         disabled=detail):
                st.session_state[show_key] = not st.session_state.get(show_key, False)
                st.rerun()
            with st.container(key=f"{'lkon' if liked else 'lkoff'}_{k}"):
                if st.button(str(len(p["likes"])), key=f"lk_{k}", help=TN("n_so_like"), type="tertiary",
                             icon=":material/favorite:" if liked else ":material/favorite_border:"):
                    so.toggle_like(user, pid)
                    st.rerun()
            if not mine:
                if st.button(" ", key=f"sv_{k}", help=TN("n_so_save"), type="tertiary", icon=":material/bookmark_add:"):
                    st.toast(TN("n_so_saved") if _save_to_history(user, p) else TN("n_so_save_fail"))
                with st.container(key=f"rp_{k}"):
                    if st.button(" ", key=f"rpb_{k}", help=TN("n_so_report"), type="tertiary", icon=":material/flag:"):
                        so.report(user, pid)
                        st.toast(TN("n_so_reported"))
            else:
                with st.container(key=f"rm_{k}"):
                    if st.button(" ", key=f"rmb_{k}", help=TN("n_so_unshare"), type="tertiary", icon=":material/delete:"):
                        so.unshare(user, pid)
                        st.rerun()

            if cpu:
                with st.container(key=f"tools_{k}", horizontal=True):
                    cpu.post_tools(p, user, _tier_of(user), k)

            with st.container(key=f"vw_{k}"):
                st.markdown(f'<span class="vsx-views">{_ST["eye"]} {so.view_count(p)} <span style="opacity:.8">{_E(TN("n_so_views"))}</span></span>',
                            unsafe_allow_html=True)

        # commentaires (repliés par défaut ; le compteur sur l'icône les ouvre)
        if detail or st.session_state.get(show_key, False):
            _best = p.get("best", "")
            _all = p["comments"]
            _roots = [c for c in _all if not c.get("parent")][-(100 if detail else 20):]
            _roots = sorted(_roots, key=lambda c: c["id"] != _best)      # la meilleure réponse remonte en tête
            _rkey = f"rp_{k}"

            def _one(cm: dict, reply: bool = False) -> None:
                _isbest = bool(_best) and cm["id"] == _best
                _badge = f'<span class="vsx-best">{_E(TN("n_cp_best"))}</span>' if _isbest else ""
                _to = f'<div class="vsx-rto">{_E(TN("n_cp_cm_reply_to", name=cm["to"]))}</div>' if cm.get("to") else ""
                st.markdown(f'<div class="vsx-cm">{_avatar(cm["user"])}' +
                            f'<div class="t"><b>{_E(cm["user"])}</b>{_plan_badge(cm["user"])}{_badge}<span>· {_E(_ago(cm["ts"]))}</span>{_to or "<br>"}{_E(cm["text"])}</div></div>',
                            unsafe_allow_html=True)
                _lk = cm.get("likes", [])
                _liked = user in _lk
                with st.container(horizontal=True, key=f"cx_{k}_{cm['id']}"):
                    with st.container(key=f"{'cl_on' if _liked else 'cl_off'}_{k}_{cm['id']}"):
                        if st.button(str(len(_lk)) if _lk else " ", key=f"cl_{k}_{cm['id']}", type="tertiary",
                                     icon=":material/favorite:" if _liked else ":material/favorite_border:", help=TN("n_cp_cm_like")):
                            so.like_comment(user, pid, cm["id"])
                            st.rerun()
                    if st.button(TN("n_cp_cm_reply"), key=f"rb_{k}_{cm['id']}", type="tertiary", icon=":material/reply:"):
                        st.session_state[_rkey] = "" if st.session_state.get(_rkey) == cm["id"] else cm["id"]
                        st.rerun()
                    if cpu and cm["user"] != user:
                        _th = user in cm.get("thanks", [])
                        if st.button(str(len(cm.get("thanks", []))) if cm.get("thanks") else " ", key=f"th_{k}_{cm['id']}", type="tertiary",
                                     help=TN("n_cp_thanked") if _th else TN("n_cp_thank"),
                                     icon=":material/volunteer_activism:" if _th else ":material/thumb_up:"):
                            cp.thank(user, pid, cm["id"])
                            st.rerun()
                    if cpu and mine and cm["user"] != user and not reply:
                        if st.button(" ", key=f"bs_{k}_{cm['id']}", type="tertiary", help=TN("n_cp_best_mark"),
                                     icon=":material/check_circle:" if _isbest else ":material/task_alt:"):
                            cp.mark_best(user, pid, cm["id"])
                            st.rerun()
                    if cm["user"] == user or mine:
                        if st.button(" ", key=f"dc_{k}_{cm['id']}", help=TN("n_so_unshare"), type="tertiary", icon=":material/delete:"):
                            so.delete_comment(user, pid, cm["id"])
                            st.rerun()
                if not detail and st.session_state.get(_rkey) == cm["id"]:
                    with st.form(f"rf_{k}_{cm['id']}", clear_on_submit=True, border=False):
                        f1, f2, f3 = st.columns([10, 1, 1], vertical_alignment="center")
                        rt = f1.text_input(TN("n_cp_cm_reply_ph", name=cm["user"]), max_chars=so.MAX_COMMENT, key=f"rt_{k}_{cm['id']}",
                                           label_visibility="collapsed", placeholder=TN("n_cp_cm_reply_ph", name=cm["user"]))
                        go = f2.form_submit_button(" ", key=f"rfs_{k}_{cm['id']}", icon=":material/send:", type="tertiary", help=TN("n_so_send"))
                        no = f3.form_submit_button(" ", key=f"rfc_{k}_{cm['id']}", icon=":material/close:", type="tertiary", help=TN("n_cp_cm_cancel"))
                        if no:
                            st.session_state[_rkey] = ""
                            st.rerun()
                        if go and rt.strip():
                            ok, code = so.add_comment(user, pid, rt, parent=cm["id"])
                            if ok:
                                st.session_state[_rkey] = ""
                                st.rerun()
                            elif code == "limit":
                                st.warning(TN("n_so_comment_limit"))

            for cm in _roots:
                _one(cm)
                _kids = [c for c in _all if c.get("parent") == cm["id"]]
                if _kids:
                    with st.container(key=f"rpl_{k}_{cm['id']}"):
                        for kid in _kids:
                            _one(kid, reply=True)
            _tg = next((c for c in _all if c["id"] == st.session_state.get(_rkey)), None) if detail else None
            with st.container(key=f"rbar_{k}" if detail else f"rinl_{k}"):
                if _tg:
                    q1, q2 = st.columns([9, 1], vertical_alignment="center")
                    q1.markdown(f'<div class="vsx-rto" style="margin:0"><b>{_E(TN("n_cp_cm_replying", name=_tg["user"]))}</b> · {_E(_tg["text"][:60])}</div>',
                                unsafe_allow_html=True)
                    if q2.button(" ", key=f"rcl_{k}", type="tertiary", icon=":material/close:", help=TN("n_cp_cm_cancel")):
                        st.session_state[_rkey] = ""
                        st.rerun()
                with st.form(f"cf_{k}", clear_on_submit=True, border=False):
                    c_in, c_btn = st.columns([8, 1], vertical_alignment="center")
                    _ph = TN("n_cp_cm_reply_ph", name=_tg["user"]) if _tg else (TN("n_cp_cm_post_ph") if detail else TN("n_so_comment_ph"))
                    txt = c_in.text_input(_ph, max_chars=so.MAX_COMMENT, key=f"ct_{k}", label_visibility="collapsed", placeholder=_ph)
                    sent = c_btn.form_submit_button(" ", icon=":material/send:", type="tertiary", help=TN("n_so_send"))
                    if sent and txt.strip():
                        ok, code = so.add_comment(user, pid, txt, parent=_tg["id"] if _tg else "")
                        if ok:
                            st.session_state[_rkey] = ""
                            st.rerun()
                        elif code == "limit":
                            st.warning(TN("n_so_comment_limit"))


def _open_post(pid: str) -> None:
    st.session_state["so_post"] = pid
    st.session_state.pop("so_profile", None)
    st.rerun()


def _render_post_detail(user: str, pid: str) -> None:
    """Page d'un post (façon X) : le post en entier, ses commentaires, et la barre de réponse collée en bas."""
    if st.button(TN("n_cp_post_title"), key="po_back", type="tertiary", icon=":material/arrow_back:"):
        st.session_state.pop("so_post", None)
        st.rerun()
    p = so.get_post(pid)
    if not p or p.get("hidden"):
        st.session_state.pop("so_post", None)
        st.info(TN("n_cp_post_gone"))
        return
    _post_card(p, user, "d", detail=True)


# ───────────── onglets ─────────────
def _tab_feed(user: str) -> None:
    c1, c2, c3 = st.columns([2.2, 1.4, 1.4])
    q = c1.text_input(TN("n_so_search"), key="so_q", label_visibility="collapsed", placeholder=TN("n_so_search"))
    sort = c2.selectbox("sort", ["recent", "popular", "friends"], key="so_sort", label_visibility="collapsed",
                        format_func=lambda s: TN(f"n_so_sort_{s}"))
    tag = c3.selectbox("tag", [""] + so.top_tags(), key="so_tag", label_visibility="collapsed",
                       format_func=lambda t: "#" + t if t else TN("n_so_all_tags"))
    authors = so.friends_of(user) if sort == "friends" else None
    posts = so.feed(q, tag, "popular" if sort == "popular" else "recent", authors)
    if not posts:
        st.info(TN("n_so_nofeed") if sort != "friends" else TN("n_so_nofriendfeed"))
        return
    for p in posts:
        _post_card(p, user, "f")


def _person(name: str, extra: str = "") -> str:
    av = _avatar(name).replace('class="vsx-av"', 'class="vsx-av" style="position:static;width:32px;height:32px;font-size:.75rem;flex:none"')
    return f'<div style="display:flex;align-items:center;gap:10px">{av}<b>{_E(name)}</b>{extra}</div>'


def _person_link(name: str, ctx: str, extra: str = "") -> None:
    """Ligne unique avatar + nom + badge du plan ; un bouton invisible au-dessus ouvre le profil public."""
    with st.container(key=f"pr_{ctx}_{name}"):
        st.markdown(f'<div class="vsx-prow">{_avatar(name)}<b>{_E(name)}</b>{_plan_badge(name)}' + (f"<em>{extra}</em>" if extra else "") + "</div>",
                    unsafe_allow_html=True)
        with st.container(key=f"pn_{ctx}_{name}"):
            if st.button(" ", key=f"pnb_{ctx}_{name}", help=TN("n_pf_open")):
                st.session_state["so_profile"] = name
                st.rerun()


def _tab_friends(user: str) -> None:
    req = so.requests_of(user)
    if req["incoming"]:
        st.markdown("#### " + TN("n_so_incoming", n=len(req["incoming"])))
        for u in req["incoming"]:
            a, b, c = st.columns([6, 1, 1], vertical_alignment="center")
            with a:
                _person_link(u, "rq")
            if b.button(" ", key=f"ac_{u}", help=TN("n_so_accept"), type="tertiary", icon=":material/check:"):
                if so.accept(user, u):
                    st.toast(TN("n_so_now_friends", name=u))
                st.rerun()
            if c.button(" ", key=f"dn_{u}", help=TN("n_so_decline"), type="tertiary", icon=":material/close:"):
                so.decline(user, u)
                st.rerun()
    st.markdown("#### " + TN("n_so_find"))
    q = st.text_input(TN("n_so_find_ph"), key="so_find", label_visibility="collapsed", placeholder=TN("n_so_find_ph"))
    for u in so.search_users(user, q):
        a, b = st.columns([4, 2], vertical_alignment="center")
        with a:
            _person_link(u, "sr")
        rel = so.relation(user, u)
        if rel == "none":
            if b.button(TN("n_so_add"), key=f"fa_{u}", use_container_width=True, icon=":material/person_add:"):
                so.send_request(user, u)
                st.rerun()
        else:
            ico, txt = (_ST["friend"], TN("n_so_friend")) if rel == "friend" else (_ST["wait"], TN("n_so_pending"))
            b.markdown(f'<span class="vsx-status">{ico} {_E(txt)}</span>', unsafe_allow_html=True)
    fr = so.friends_of(user)
    st.markdown("#### " + TN("n_so_my_friends", n=len(fr)))
    if not fr:
        st.caption(TN("n_so_no_friends"))
    for u in fr:
        a, b = st.columns([6, 1], vertical_alignment="center")
        with a:
            _person_link(u, "fr", "· " + _E(TN("n_so_posts_n", n=len(so.my_posts(u)))))
        if b.button(" ", key=f"rf_{u}", help=TN("n_so_remove"), type="tertiary", icon=":material/person_remove:"):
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


def _fmt_date(iso: str) -> str:
    try:
        from datetime import datetime as _dt
        months = {"fr": "janvier février mars avril mai juin juillet août septembre octobre novembre décembre",
                  "en": "January February March April May June July August September October November December",
                  "es": "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre",
                  "de": "Januar Februar März April Mai Juni Juli August September Oktober November Dezember"}
        lang = st.session_state.get("lang", "fr")
        d = _dt.fromisoformat(iso[:10])
        return f"{months.get(lang, months['fr']).split()[d.month - 1]} {d.year}"
    except Exception:
        return ""


_IC_PIN = '<svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/></svg>'
_IC_LINK = '<svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/></svg>'
_IC_CAL = '<svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="18" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/></svg>'


def _render_profile(user: str, tier: int, target: str) -> None:
    """Profil public d'un membre, façon X : bandeau, avatar, plan, description, stats, posts / amis."""
    if st.button(TN("n_pf_back"), key="pf_back", type="tertiary", icon=":material/arrow_back:"):
        st.session_state.pop("so_profile", None)
        st.rerun()
    prof = so.get_profile(target)
    stt = so.profile_stats(target)
    rel = so.relation(user, target)
    since = _fmt_date(so.member_since(target))
    meta = []
    if prof["location"]:
        meta.append(f'<span>{_IC_PIN}{_E(prof["location"])}</span>')
    if prof["website"]:
        shown = prof["website"].split("://", 1)[-1].rstrip("/")
        meta.append(f'<span>{_IC_LINK}<a href="{_E(prof["website"], quote=True)}" target="_blank" rel="noopener noreferrer nofollow ugc">{_E(shown)}</a></span>')
    if since:
        meta.append(f'<span>{_IC_CAL}{_E(TN("n_pf_joined", date=since))}</span>')
    bio = _E(prof["bio"]) if prof["bio"] else f'<span class="vsx-handle">{_E(TN("n_pf_no_bio"))}</span>'
    chip = f' <span class="vsx-status">{_ST["friend"]} {_E(TN("n_pf_is_friend"))}</span>' if rel == "friend" else ""
    with st.container(key="pf_card"):
        st.markdown(
            '<div class="vsx-cover"></div><div class="vsx-phead">'
            f'{_avatar(target, "vsx-pav")}'
            f'<div class="vsx-pname">{_E(target)}{_plan_badge(target, 24)}{chip}</div>'
            f'<div class="vsx-handle">@{_E(target.replace(" ", "").lower())}</div>'
            f'<div class="vsx-pbio">{bio}</div>'
            f'<div class="vsx-pmeta">{"".join(meta)}</div>'
            '<div class="vsx-pstats">'
            f'<div class="vsx-pstat"><b>{stt["friends"]}</b><span>{_E(TN("n_pf_friends"))}</span></div>'
            f'<div class="vsx-pstat"><b>{stt["posts"]}</b><span>{_E(TN("n_pf_posts"))}</span></div>'
            f'<div class="vsx-pstat"><b>{stt["likes"]}</b><span>{_E(TN("n_pf_likes"))}</span></div>'
            f'<div class="vsx-pstat"><b>{stt["views"]}</b><span>{_E(TN("n_pf_views"))}</span></div>'
            + (f'<div class="vsx-pstat"><b>{stt.get("thanks", 0)}</b><span>{_E(TN("n_cp_pf_thanks"))}</span></div>' if cpu else "") +
            '</div></div>', unsafe_allow_html=True)
        if cpu:
            cpu.gami_card(target, full=(rel == "self"))

        editing_key = "pf_editing"
        with st.container(key="pf_act"):
            if rel == "self":
                if st.button(TN("n_pf_edit"), key="pf_edit_btn"):
                    st.session_state[editing_key] = not st.session_state.get(editing_key, False)
                    st.rerun()
            elif rel in ("none", "incoming"):
                if st.button(TN("n_so_follow"), key="pf_follow", type="primary"):
                    (so.accept if rel == "incoming" else so.send_request)(user, target)
                    st.toast(TN("n_so_now_friends", name=target) if rel == "incoming" else TN("n_so_req_sent"))
                    st.rerun()
            elif rel == "outgoing":
                st.button(TN("n_so_pending"), key="pf_follow", disabled=True)

    if rel == "self" and st.session_state.get(editing_key):
        with st.form("pf_form", border=False):
            nb = st.text_area(TN("n_pf_bio"), value=prof["bio"], max_chars=so.BIO_MAX, placeholder=TN("n_pf_bio_ph"), height=90)
            c1, c2 = st.columns(2)
            nl = c1.text_input(TN("n_pf_loc"), value=prof["location"], max_chars=so.LOC_MAX)
            nw = c2.text_input(TN("n_pf_web"), value=prof["website"], max_chars=so.WEB_MAX, placeholder="https://")
            if st.form_submit_button(TN("n_pf_save"), type="primary", icon=":material/check:"):
                ok, _err = so.save_profile(user, nb, nl, nw)
                if ok:
                    st.session_state[editing_key] = False
                    st.toast(TN("n_pf_saved"))
                    st.rerun()
                else:
                    st.error(TN("n_pf_bad_url"))

    t_posts, t_friends = st.tabs([TN("n_pf_posts") + f" ({stt['posts']})", TN("n_pf_friends") + f" ({stt['friends']})"])
    with t_posts:
        plist = so.posts_by(target)
        if not plist:
            st.caption(TN("n_pf_no_posts"))
        for p in plist:
            _post_card(p, user, "p")
    with t_friends:
        fr = so.friends_of(target)
        if not fr:
            st.caption(TN("n_pf_no_friends"))
        for u in fr:
            _person_link(u, "pf")


def open_profile(name: str) -> None:
    """À appeler depuis un bouton (ex. page Profil) : ouvre la page publique d'un membre dans la Communauté."""
    st.session_state["so_profile"] = name
    st.session_state["page"] = "communaute"
    st.rerun()


def render_social(user: str, tier: int = 0) -> None:
    apply_widget_fix()
    _dark = st.session_state.get("theme", "light") == "dark"
    _vars = ("--vsx-ink:#E7E9EA;--vsx-bg:#0F1419;--vsx-mut:#8B98A5;" if _dark else "--vsx-ink:#0F1419;--vsx-bg:#FFFFFF;--vsx-mut:#536471;") + f"--vsx-acc:{st.session_state.get('cfg_accent', '#2E6DB4')};"
    _bcss = ""
    try:
        from src.ui.usermenu import _BADGE_CSS  # type: ignore[import-not-found]
        _bcss = _BADGE_CSS
    except Exception:
        pass
    st.markdown(_CSS + (cpu.CSS if cpu else "") + f"<style>.st-key-so_wrap{{{_vars}}}{_bcss}</style>", unsafe_allow_html=True)
    with st.container(key="so_wrap"):
        st.markdown(f'<div class="vsx-page-title">{_E(TN("n_so_title"))}</div><div class="vsx-page-sub">{_E(TN("n_so_sub"))}</div>',
                    unsafe_allow_html=True)
        try:
            from src.ui.help_assistant import render_help_hint  # type: ignore[import-not-found]
            render_help_hint("communaute")
        except Exception:
            pass
        if st.session_state.get("so_profile"):
            _render_profile(user, tier, st.session_state["so_profile"])
            return
        if st.session_state.get("so_post"):
            _render_post_detail(user, st.session_state["so_post"])
            return
        _, _bt = st.columns([3, 1])
        if _bt.button(TN("n_pf_mine"), key="so_myprof", icon=":material/account_circle:", type="tertiary"):
            st.session_state["so_profile"] = user
            st.rerun()
        req_n = len(so.requests_of(user)["incoming"])
        if not cpu:
            t1, t2, t3 = st.tabs([TN("n_so_tab_feed"), TN("n_so_tab_friends") + (f" ({req_n})" if req_n else ""), TN("n_so_tab_mine")])
            with t1:
                _tab_feed(user)
            with t2:
                _tab_friends(user)
            with t3:
                _tab_mine(user, tier)
            return
        cpu.gami_card(user)
        t0, t1, tg, t2, t3 = st.tabs([TN("n_cp_tab_foryou"), TN("n_so_tab_feed"), TN("n_cp_tab_groups"),
                                      TN("n_so_tab_friends") + (f" ({req_n})" if req_n else ""), TN("n_so_tab_mine")])
        with t0:
            cpu.render_for_you(user, tier, _post_card)
        with t1:
            _tab_feed(user)
        with tg:
            cpu.render_groups(user, tier, _post_card)
        with t2:
            _tab_friends(user)
        with t3:
            _tab_mine(user, tier)


# ───────────── admin : modération ─────────────
def render_social_admin() -> None:
    st.markdown("#### " + TN("n_so_admin_title"))
    rp = so.reported_posts()
    if not rp:
        st.caption(TN("n_so_admin_none"))
    for p in rp:
        with st.container(border=True):
            flag = (" · " + TN("n_so_hidden")) if p["hidden"] else ""
            st.markdown(f"**{p['title']}** — {p['author']}{flag} · {len(p['reports'])} signalement(s)")
            st.caption(" | ".join(p["notes"][:2])[:200])
            a, b = st.columns(2)
            if a.button(TN("n_so_admin_keep"), key=f"ak_{p['id']}", use_container_width=True, icon=":material/check:"):
                so.restore(p["id"])
                st.rerun()
            if b.button(TN("n_so_admin_del"), key=f"ad_{p['id']}", use_container_width=True, icon=":material/delete:"):
                so.unshare("", p["id"], admin=True)
                st.rerun()