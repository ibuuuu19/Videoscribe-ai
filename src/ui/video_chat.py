"""
Chat avec la vidéo (Premium+) : conversation avec mémoire, réponses ancrées dans les notes et sources citées [n].
Si l'IA est indisponible, repli automatique sur la recherche locale `answer_question` (aucune question perdue).

Intégration (page d'analyse, onglet Studio) :
    from src.ui.video_chat import render_video_chat
    render_video_chat(data, tier, user, header=False)
"""

import re

import streamlit as st

from src.ui.i18n_new import TN  # type: ignore[import-not-found]
from src.ui.widget_fix import apply_widget_fix  # type: ignore[import-not-found]
from src.ui.llm_tools import ask_text  # type: ignore[import-not-found]

_SYS = (
    "Tu es l'assistant d'étude d'une vidéo. Réponds UNIQUEMENT à partir des sections numérotées ci-dessous, en @LANG@, "
    "de façon claire et concise (2 à 6 phrases, listes courtes si utile). Tiens compte de la conversation précédente. "
    "Cite les sections utilisées sous la forme [n] à la fin des phrases concernées. Si la réponse n'est pas dans les sections, "
    "dis-le franchement au lieu d'inventer. N'invente aucun fait, chiffre ou citation.\n\nTitre : {title}\nSections :\n{ctx}"
)


def _context(result: dict, limit: int = 8000) -> str:
    notes = result.get("notes") or []
    if isinstance(notes, str):
        notes = [notes]
    txt = "\n".join(f"[{i}] {n}" for i, n in enumerate(notes, 1) if n)
    return txt[:limit]


def _fallback(question: str, result: dict):
    """Repli local sans IA : (réponse, sections) ou (None, [])."""
    try:
        from src.ui.utils import answer_question  # type: ignore[import-not-found]
        ans, refs = answer_question(question, result.get("notes", []))
        return ans, list(refs or [])
    except Exception:
        return None, []


def _ask(question: str, hist: list, result: dict):
    sys = _SYS.replace("@LANG@", TN("n_mx_lang")).format(title=result.get("title", ""), ctx=_context(result))
    ans = ask_text(sys, hist[-9:] + [{"role": "user", "content": question}])
    if ans:
        refs = sorted({int(n) for n in re.findall(r"\[(\d{1,3})\]", ans)})
        return ans, refs
    return _fallback(question, result)


def _as_text(hist: list, title: str) -> str:
    lines = [title, ""]
    for m in hist:
        lines.append(("Q : " if m["role"] == "user" else "R : ") + m["content"] + "\n")
    return "\n".join(lines)


def _submit(k: str, result: dict, user: str) -> None:
    S = st.session_state
    q = " ".join(str(S.get(f"{k}_in", "")).split())
    if not q:
        return
    S[f"{k}_in"] = ""
    S[f"{k}_pending"] = q


def render_video_chat(result: dict, tier: int, user: str = "", header: bool = True) -> None:
    if not result:
        return
    apply_widget_fix()
    if header:
        st.markdown("### 💬 " + TN("n_vc_title"))
    if tier < 3:
        st.info("🔒 " + TN("n_vc_locked"))
        return
    S = st.session_state
    k = f"vc_{result.get('video_id', 'x')}"
    hist = S.setdefault(k, [])

    for m in hist:
        with st.chat_message(m["role"]):
            st.markdown(m["content"])
            if m.get("refs"):
                st.caption(TN("n_vc_src", s=", ".join(map(str, m["refs"]))))

    if not hist:
        st.caption(TN("n_vc_hint"))
        st.caption(TN("n_vc_try"))
        cols = st.columns(3)
        for i, key in enumerate(("n_vc_s1", "n_vc_s2", "n_vc_s3")):
            if cols[i].button(TN(key), key=f"{k}_s{i}", use_container_width=True):
                S[f"{k}_pending"] = TN(key)
                st.rerun()

    with st.form(f"{k}_form", clear_on_submit=True):
        st.text_input(TN("n_vc_ask"), placeholder=TN("n_vc_ph"), max_chars=400, label_visibility="collapsed", key=f"{k}_in")
        st.form_submit_button(TN("n_vc_send"), use_container_width=True, type="primary", on_click=_submit, args=(k, result, user))

    q = S.pop(f"{k}_pending", None)
    if q:
        with st.chat_message("user"):
            st.markdown(q)
        with st.chat_message("assistant"):
            with st.spinner(TN("n_vc_wait")):
                ans, refs = _ask(q, hist, result)
        hist.append({"role": "user", "content": q})
        hist.append({"role": "assistant", "content": ans or TN("n_vc_fail"), "refs": refs if ans else []})
        try:
            from src.study_log import log_study  # type: ignore[import-not-found]
            if ans and user:
                log_study(user, "chat", str(result.get("video_id", "")))
        except Exception:
            pass
        st.rerun()

    if hist:
        c1, c2 = st.columns(2)
        c1.download_button(TN("n_vc_dl"), _as_text(hist, str(result.get("title", ""))), file_name="chat_video.txt",
                           key=f"{k}_dl", use_container_width=True)
        if c2.button(TN("n_vc_clear"), key=f"{k}_clr", use_container_width=True):
            S[k] = []
            st.rerun()