"""
Examen blanc chronométré : QCM générés depuis les notes, minuteur, correction détaillée.
Basique : 5 questions / 8 min — Premium et plus : 10 questions / 15 min.

Intégration (page d'analyse, onglet Quiz) :
    from src.ui.mock_exam import render_mock_exam
    render_mock_exam(st.session_state.result, tier, user)
"""

import time

import streamlit as st
import streamlit.components.v1 as components

from src.ui.widget_fix import apply_widget_fix  # type: ignore[import-not-found]
from src.ui.llm_tools import ask_json, notes_text  # type: ignore[import-not-found]

_SYS = (
    "Tu crées un examen blanc à choix multiples en français correct, uniquement à partir des notes fournies. "
    "N'invente aucun fait. Réponds UNIQUEMENT en JSON : "
    '{"questions":[{"q":"…","options":["A","B","C","D"],"answer":0,"why":"explication courte"}]} '
    "où answer est l'index (0 à 3) de la bonne option. Une seule bonne réponse, distracteurs plausibles."
)


def _limits(tier: int):
    return (5, 8) if tier < 2 else (10, 15)


def _valid(q) -> bool:
    try:
        o = q["options"]
        return bool(q["q"]) and len(o) == 4 and len(set(map(str, o))) == 4 and int(q["answer"]) in range(4)
    except Exception:
        return False


def _timer(deadline: float) -> None:
    left = max(0, int(deadline - time.time()))
    components.html(
        f'<div id="t" style="font:800 22px system-ui;text-align:center;color:#6c5ce7"></div>'
        f'<script>let s={left};const e=document.getElementById("t");'
        'function f(){const m=String(Math.floor(s/60)).padStart(2,"0"),x=String(s%60).padStart(2,"0");'
        'e.textContent="⏱ "+m+":"+x;if(s>0){s--;setTimeout(f,1000)}else{e.textContent="⏱ Temps écoulé — validez vos réponses"}}f();</script>',
        height=40)


def render_mock_exam(result: dict, tier: int, user: str = "", header: bool = True) -> None:
    if not result:
        return
    apply_widget_fix()
    if header:
        st.markdown("### 📝 Examen blanc chronométré")
    if tier < 1:
        st.info("🔒 Examen blanc — disponible avec la formule Basique (5 questions) ou Premium (10 questions).")
        return
    n, minutes = _limits(tier)
    k = f"mx_{result.get('video_id','x')}"
    S = st.session_state
    if k not in S:
        if st.button(f"Commencer ({n} questions · {minutes} min)", key=f"{k}_go", type="primary", use_container_width=True):
            with st.spinner("Préparation de l'examen…"):
                d = ask_json(_SYS, f"Crée {n} questions.\nNotes :\n{notes_text(result)}")
            qs = [q for q in (d or {}).get("questions", []) if _valid(q)][:n]
            if len(qs) < 3:
                st.error("Impossible de générer l'examen pour le moment.")
                return
            S[k] = {"qs": qs, "end": time.time() + minutes * 60, "done": False}
            st.rerun()
        return
    ex = S[k]
    if not ex["done"]:
        _timer(ex["end"])
        with st.form(f"{k}_form"):
            for i, q in enumerate(ex["qs"]):
                st.radio(f"{i+1}. {q['q']}", q["options"], index=None, key=f"{k}_a{i}")
            if st.form_submit_button("Valider l'examen", use_container_width=True, type="primary"):
                ex["late"] = time.time() > ex["end"]
                ex["done"] = True
                good = sum(1 for i, q in enumerate(ex["qs"]) if S.get(f"{k}_a{i}") == q["options"][int(q["answer"])])
                ex["score"] = good
                try:  # garde le meilleur score par vidéo (session)
                    best = S.setdefault("mx_best", {})
                    best[k] = max(best.get(k, 0), good)
                except Exception:
                    pass
                st.rerun()
        return
    total = len(ex["qs"])
    st.metric("Score", f"{ex['score']} / {total}", delta=f"{round(100*ex['score']/total)} %")
    if ex.get("late"):
        st.caption("Temps dépassé : l'examen a été rendu après la fin du minuteur.")
    for i, q in enumerate(ex["qs"]):
        right = q["options"][int(q["answer"])]
        mine = S.get(f"{k}_a{i}")
        ok = mine == right
        st.markdown(f"{'✅' if ok else '❌'} **{i+1}. {q['q']}**")
        if not ok:
            st.caption(f"Votre réponse : {mine or '—'}")
        st.caption(f"Bonne réponse : {right}. {q.get('why','')}")
    if st.button("Recommencer", key=f"{k}_again", use_container_width=True):
        for i in range(len(ex["qs"])):
            S.pop(f"{k}_a{i}", None)
        S.pop(k, None)
        st.rerun()