"""
Pack publication YouTube (Premium) : description SEO, chapitres, tags, hashtags — copiables en un clic.

Intégration (page d'analyse, dans le bloc des outils créateurs) :
    from src.ui.publish_pack import render_publish_pack
    render_publish_pack(st.session_state.result, tier)
"""

import streamlit as st

from src.ui.i18n_new import TN  # type: ignore[import-not-found]
from src.ui.widget_fix import apply_widget_fix  # type: ignore[import-not-found]
from src.ui.llm_tools import ask_json, notes_text  # type: ignore[import-not-found]
try:
    from src.ui.textfix import fix_note  # type: ignore[import-not-found]
except ImportError:  # textfix.py pas encore installé : on garde le texte tel quel
    def fix_note(x):  # type: ignore[misc]
        return x

_SYS = (
    "Tu es un expert YouTube SEO. À partir des notes d'une vidéo, tu rédiges un pack de publication en @LANG@. "
    "N'invente AUCUN fait ni chiffre absent des notes. "
    "Réponds UNIQUEMENT en JSON : "
    '{"titre":"…","description":"3 à 5 phrases accrocheuses avec appel à l\'action","chapitres":[{"t":"00:00","titre":"…"}],'
    '"tags":["8 à 12 mots-clés"],"hashtags":["#3à5"]}. '
    "Les chapitres commencent à 00:00 et sont en ordre croissant (5 à 8 chapitres, horodatage estimé de façon régulière)."
)


def _build(result: dict):
    user = f"Titre actuel : {result.get('title','')}\nNotes de la vidéo :\n{notes_text(result)}"
    return ask_json(_SYS.replace("@LANG@", TN("n_pp_lang")), user)


def _as_text(d: dict) -> str:
    ch = "\n".join(f"{c.get('t','')} {c.get('titre','')}" for c in d.get("chapitres", []))
    return (f"{d.get('titre','')}\n\n{d.get('description','')}\n\n{ch}\n\n"
            + " ".join(d.get("hashtags", [])) + "\n\n" + TN("n_pp_g") + " : " + ", ".join(d.get("tags", [])))


def render_publish_pack(result: dict, tier: int, header: bool = True) -> None:
    if not result:
        return
    apply_widget_fix()
    if header:
        st.markdown("### 🚀 " + TN("n_pp_title"))
    if tier < 2:
        st.info("🔒 " + TN("n_pp_locked"))
        return
    key = f"pp_{result.get('video_id','x')}"
    if st.button(TN("n_pp_go"), key=f"{key}_go", type="primary", use_container_width=True):
        with st.spinner(TN("n_pp_wait")):
            d = _build(result)
        if not d:
            st.error(TN("n_pp_fail"))
        else:
            for k in ("titre", "description"):
                d[k] = fix_note(str(d.get(k, ""))) if st.session_state.get("cfg_lang", "fr") == "fr" else str(d.get(k, ""))
            st.session_state[key] = d
    d = st.session_state.get(key)
    if d:
        st.text_input(TN("n_pp_t"), d.get("titre", ""), key=f"{key}_t")
        st.text_area(TN("n_pp_d"), d.get("description", ""), height=140, key=f"{key}_d")
        st.text_area(TN("n_pp_ch"), "\n".join(f"{c.get('t','')} {c.get('titre','')}" for c in d.get("chapitres", [])),
                     height=150, key=f"{key}_c")
        st.text_input(TN("n_pp_h"), " ".join(d.get("hashtags", [])), key=f"{key}_h")
        st.text_area(TN("n_pp_g"), ", ".join(d.get("tags", [])), height=80, key=f"{key}_g")
        st.download_button("⬇ " + TN("n_pp_dl"), _as_text(d), file_name="pack_publication.txt", use_container_width=True, key=f"{key}_dl")