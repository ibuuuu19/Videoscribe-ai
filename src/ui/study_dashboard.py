"""
Tableau de bord d'étude : série de jours, objectif hebdomadaire, activité sur 14 jours, scores des examens blancs.

Intégration (page Stats) :
    from src.ui.study_dashboard import render_study_dashboard
    render_study_dashboard(user, tier)
"""

import streamlit as st

from src.ui.i18n_new import TN  # type: ignore[import-not-found]
from src.ui.widget_fix import apply_widget_fix  # type: ignore[import-not-found]
from src.study_log import streak, week_count, get_goal, set_goal, recent_scores, daily_counts  # type: ignore[import-not-found]


def _save_goal(user: str) -> None:
    set_goal(user, st.session_state.get("sd_goal", 5))
    st.toast(TN("n_sd_goal_saved"))


def render_study_dashboard(user: str, tier: int = 0, header: bool = True) -> None:
    if not user:
        return
    apply_widget_fix()
    if header:
        st.markdown("### 📈 " + TN("n_sd_title"))
    goal, done, run = get_goal(user), week_count(user), streak(user)
    scores = recent_scores(user)
    avg = round(sum(s for _, s in scores) / len(scores)) if scores else None

    c1, c2, c3 = st.columns(3)
    c1.metric(TN("n_sd_streak"), f"{run} " + TN("n_days"))
    c2.metric(TN("n_sd_week"), f"{min(done, 7)} / {goal}")
    c3.metric(TN("n_sd_avg"), f"{avg} %" if avg is not None else "—")

    st.progress(min(1.0, done / goal) if goal else 0.0)
    if done >= goal:
        st.success(TN("n_sd_reached"))
    elif run == 0:
        st.caption(TN("n_sd_start"))

    cnt = daily_counts(user, 14)
    if any(n for _, n in cnt):
        st.caption(TN("n_sd_activity"))
        st.bar_chart({d.strftime("%d/%m"): n for d, n in cnt}, height=170)
    if scores and tier >= 1:
        st.caption(TN("n_sd_scores"))
        st.line_chart({f"{i + 1}. {d.strftime('%d/%m')}": s for i, (d, s) in enumerate(scores)}, height=170)
    elif scores:
        st.caption("🔒 " + TN("n_sd_scores_locked"))

    with st.expander(TN("n_sd_goal_set")):
        st.slider(TN("n_sd_goal_lbl"), 1, 7, int(goal), key="sd_goal")
        st.button(TN("n_sd_save"), key="sd_save", on_click=_save_goal, args=(user,))