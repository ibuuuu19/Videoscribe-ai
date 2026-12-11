"""
Interface du parrainage.

  Page Stats (client) :   from src.ui.referral_panel import render_referral_stats ;  render_referral_stats(user)
  Onglet admin :          from src.ui.referral_panel import render_referral_admin ;  render_referral_admin()
"""

import urllib.parse

import pandas as pd
import streamlit as st

from src import referral as rf  # type: ignore[import-not-found]
from src.ui.i18n_new import TN  # type: ignore[import-not-found]
from src.ui.widget_fix import apply_widget_fix  # type: ignore[import-not-found]


def _app_url() -> str:
    try:
        return str(st.secrets.get("APP_URL", "")).rstrip("/") or "https://videoscribe-ia.streamlit.app"
    except Exception:
        return "https://videoscribe-ia.streamlit.app"


def _my_code(user: str) -> str:
    try:
        from src.ui.storage import get_referral_code  # type: ignore[import-not-found]
        for a, u in rf.list_aliases().items():       # code personnalisé (influenceur) prioritaire s'il existe
            if u == user:
                return a
        return get_referral_code(user)
    except Exception:
        return ""


def render_referral_stats(user: str, header: bool = True) -> None:
    """Bloc « Mon parrainage » pour la page Stats."""
    if not user:
        return
    apply_widget_fix()
    c = rf.counts(user)
    pr = rf.progress(c["active"])
    code = _my_code(user)
    link = f"{_app_url()}/?ref={urllib.parse.quote(code)}"

    if header:
        st.markdown("### 🤝 " + TN("n_rf_title"))
    m1, m2, m3 = st.columns(3)
    m1.metric(TN("n_rf_signups"), c["signups"])
    m2.metric(TN("n_rf_active"), c["active"])
    m3.metric(TN("n_rf_days"), c["days"])
    st.caption(TN("n_rf_rule", d=rf.BONUS_DAYS))

    cur, nxt = pr["current"], pr["next"]
    if cur:
        st.success("🏅 " + TN("n_rf_level", name=cur["name"]))
    if nxt:
        st.progress(min(1.0, c["active"] / nxt["threshold"]))
        st.caption(TN("n_rf_next", a=c["active"], t=nxt["threshold"], name=nxt["name"], left=pr["left"]))
    else:
        st.caption(TN("n_rf_max"))

    st.text_input(TN("n_rf_code"), value=code, disabled=True, key="rf_code_show")
    st.code(link, language=None)
    msg = TN("n_rf_wa", link=link)
    st.link_button("💬 " + TN("n_rf_share"), "https://wa.me/?text=" + urllib.parse.quote(msg), use_container_width=True)

    rows = rf.recent(user)
    if rows:
        st.caption(TN("n_rf_recent"))
        df = pd.DataFrame([(n, d, "✓" if a else "…") for n, d, a in rows],
                          columns=[TN("n_rf_col_user"), TN("n_rf_col_date"), TN("n_rf_col_active")])
        st.dataframe(df, hide_index=True, use_container_width=True)
    else:
        st.caption(TN("n_rf_none"))


def render_referral_admin() -> None:
    """Onglet admin « Parrainage »."""
    apply_widget_fix()
    S = st.session_state
    flash = S.pop("_rf_flash", None)
    if flash:
        (st.success if flash[0] == "ok" else st.error)(flash[1])

    board = rf.leaderboard(100)
    st.markdown("#### Classement des parrains")
    if board:
        st.dataframe(pd.DataFrame(board).rename(columns={"user": "Parrain", "signups": "Inscrits", "active": "Actifs", "tier": "Palier"}),
                     hide_index=True, use_container_width=True)
        st.download_button("⬇ Export CSV", pd.DataFrame(board).to_csv(index=False).encode("utf-8"), "parrainage.csv", "text/csv", key="rf_csv")
    else:
        st.info("Aucun parrainage pour le moment.")

    st.markdown("#### Récompenses à accorder")
    pend = rf.pending_rewards()
    if not pend:
        st.caption("Aucun palier manuel en attente.")
    for i, (u, t) in enumerate(pend):
        c1, c2 = st.columns([3, 1])
        dur = "à vie" if int(t["days"]) >= 36500 else f"{t['days']} j"
        c1.markdown(f"**{u}** — palier **{t['name']}** ({t['threshold']} actifs) → {t['plan']} · {dur}")
        if c2.button("Accorder", key=f"rf_grant_{i}", use_container_width=True):
            ok = rf.grant_reward(u, t["key"], S.get("user", "admin"))
            S["_rf_flash"] = ("ok", f"Récompense « {t['name']} » accordée à {u}.") if ok else ("err", "Déjà accordée.")
            st.rerun()

    with st.expander("Paliers (seuils et récompenses)"):
        tiers = rf.tiers()
        edited = []
        for i, t in enumerate(tiers):
            a, b, c, d, e = st.columns([1.4, 1, 1.3, 1, 1])
            name = a.text_input("Nom", t["name"], key=f"rf_n{i}")
            thr = b.number_input("Seuil (actifs)", 1, 100000, int(t["threshold"]), key=f"rf_t{i}")
            plans = ["basique", "premium", "premium_plus"]
            plan = c.selectbox("Plan", plans, index=plans.index(t["plan"]) if t["plan"] in plans else 1, key=f"rf_p{i}")
            days = d.number_input("Jours (36500 = à vie)", 1, 36500, int(t["days"]), key=f"rf_d{i}")
            auto = e.checkbox("Auto", bool(t.get("auto")), key=f"rf_a{i}")
            edited.append({"key": t["key"], "name": name, "threshold": int(thr), "plan": plan, "days": int(days), "auto": bool(auto)})
        if st.button("Enregistrer les paliers", key="rf_save_tiers"):
            rf.set_tiers(edited)
            S["_rf_flash"] = ("ok", "Paliers enregistrés.")
            st.rerun()

    with st.expander("Codes personnalisés (influenceurs)"):
        al = rf.list_aliases()
        for a, u in al.items():
            c1, c2 = st.columns([4, 1])
            c1.markdown(f"`{a}` → **{u}**")
            if c2.button("Supprimer", key=f"rf_del_{a}"):
                rf.delete_alias(a); st.rerun()
        c1, c2, c3 = st.columns([2, 2, 1])
        new_a = c1.text_input("Code (ex. IBUUUU-VIP)", key="rf_new_alias")
        users = sorted(rf._list_users().keys())
        new_u = c2.selectbox("Compte", users, key="rf_new_user") if users else None
        if c3.button("Créer", key="rf_new_btn", use_container_width=True) and new_u:
            ok, msg = rf.set_alias(new_a, new_u)
            S["_rf_flash"] = ("ok", f"Code {msg} créé pour {new_u}.") if ok else ("err", msg)
            st.rerun()

    fl = rf.flagged()
    if fl:
        with st.expander(f"Inscriptions signalées ({len(fl)})"):
            st.caption("Plafond journalier dépassé : exclues des compteurs tant que vous ne les validez pas.")
            for i, r in enumerate(fl):
                c1, c2 = st.columns([4, 1])
                c1.markdown(f"**{r['referee']}** ← {r['referrer']} · {r['created_at'][:16]}")
                if c2.button("Valider", key=f"rf_unf_{i}"):
                    rf.unflag(r["referee"]); st.rerun()