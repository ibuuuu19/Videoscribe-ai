"""
Page Admin — Gestion des comptes clients et supervision.

Contient :
- render_admin() : Terminal administrateur (vue d'ensemble, clients,
  création, messages)

Extrait de app.py pour alléger le fichier principal (~91 lignes).

Usage:
    from src.pages.admin import render_admin
"""

import pandas as pd
import streamlit as st

from src.ui.i18n import T
from src.ui.components import ic
from src.ui.layout import hero, render_footer
from src.core.config import PLANS, PAYMENT_WAVE, CONTACT_EMAIL
from src.user_manager import (
    list_users, get_plan, register_user,
    delete_user, set_active, reset_password, set_plan,
    ADMIN_USER, ADMIN_PASS,
)
from src.history_manager import get_history, clear_history
from src.revenue_manager import record_revenue, get_revenues
from src.contact_manager import get_messages, mark_read, delete_message
from src.notification_manager import notify
from src.growth import (list_promos, create_promo, delete_promo, list_trials,
                        DURATIONS, plan_days, is_lifetime, reset_reminders)


# ═══════════════════════════════════════════════════════════════
# ⚠️ La fonction render_admin a été copiée automatiquement
#    depuis app.py par le script extract_admin.py
# ═══════════════════════════════════════════════════════════════

def render_admin():
    hero("tool", T("admin_title"), T("admin_sub"), [f'{ic("users", 13)} Clients', f'{ic("chart", 13)} Stats', f'{ic("card", 13)} {T("billing")}', f'{ic("msg", 13)} {T("tab_msgs")}'])
    
    # ═══ Sécurisation : lecture des secrets (marche en local ET cloud) ═══
    try:
        _sec_admin_user = st.secrets.get("ADMIN_USER", "admin")
        _sec_admin_pass = st.secrets.get("ADMIN_PASS", "admin123")
    except Exception:
        _sec_admin_user = "admin"
        _sec_admin_pass = "admin123"
    
    if ADMIN_USER == _sec_admin_user and ADMIN_PASS == _sec_admin_pass:
        st.warning("Mot de passe admin par défaut — personnalisez-le.")
    
        # ── Chargement des users (tolérant DB down) ──
    try:
        users = list_users()
    except Exception as e:
        print(f"[admin] list_users failed ({type(e).__name__}) → mode dégradé")
        users = {}

    rows = []
    for uname, u in users.items():
        try:
            hist = get_history(uname); pl = get_plan(uname)
            _is_adm = u.get("role") == "admin"
            _exp_raw = u.get("premium_expires")
            if _is_adm:
                _plan_lbl, _exp_lbl = "Premium+ (admin)", "Permanent"
            elif pl != "free":
                _plan_lbl = PLANS[pl]["name"]
                _exp_lbl = "À vie" if is_lifetime(_exp_raw) else str(_exp_raw or "")[:10] or "—"
            else:
                _plan_lbl, _exp_lbl = "Gratuit", "—"
            rows.append({
                "Utilisateur": uname,
                "Rôle": u.get("role", "client"),
                "Plan": _plan_lbl,
                "Expire le": _exp_lbl,
                "Email": u.get("email") or "—",
                "Créé le": u.get("created_at", "")[:10],
                "Analyses": len(hist),
                "Temps (s)": round(sum(h.get("processing_time", 0) for h in hist), 1),
                "Statut": "Actif" if u.get("active", True) else "Suspendu",
            })
        except Exception as e:
            print(f"[admin] row build failed for {uname}: {e}")
            continue

    # ✅ DataFrame avec colonnes par défaut si vide (évite KeyError plus bas)
    _cols = ["Utilisateur", "Rôle", "Plan", "Expire le", "Email", "Créé le", "Analyses", "Temps (s)", "Statut"]
    df_users = pd.DataFrame(rows, columns=_cols) if rows else pd.DataFrame(columns=_cols)

    clients = {u: d for u, d in users.items() if d.get("role") != "admin"}

    # ── Revenus (tolérant DB down) ──
    try:
        revenue = sum(PLANS[get_plan(u)]["monthly"] for u in users if get_plan(u) != "free")
    except Exception:
        revenue = 0

    # ── Indicateur mode dégradé ──
    if not users:
        st.warning("⚠️ Base de données indisponible — mode dégradé (aucun client chargé)")

    tab_stats, tab_clients, tab_create, tab_msgs, tab_promo, tab_subs, tab_ref, tab_soc, tab_help = st.tabs([
        T("tab_overview"), T("tab_clients"), T("tab_create"), T("tab_msgs"), "Promos & essais", "Abonnements", "Parrainage", "Communauté", "Aide"
    ])
    with tab_stats:
        c1,c2,c3,c4,c5 = st.columns(5)
        _n_analyses = int(df_users["Analyses"].sum()) if "Analyses" in df_users.columns and not df_users.empty else 0
        _total_time = df_users["Temps (s)"].sum() if "Temps (s)" in df_users.columns and not df_users.empty else 0
        c1.metric(T("accounts"), len(users))
        c2.metric(T("total_analyses"), _n_analyses)
        c3.metric(T("cum_time"), f"{_total_time:.0f} s")
        c4.metric(T("paying"), sum(1 for u in users if get_plan(u) != "free")); c5.metric(T("rev_month"), f"${revenue:,.2f}")
        st.subheader(T("analyses_by_account")); st.bar_chart(pd.DataFrame({"Analyses": [len(get_history(u)) for u in users]}, index=list(users.keys())))
        st.subheader(T("revenues"))
        try:
            revs = get_revenues()
        except Exception:
            revs = []
        gA, gB = st.columns(2)
        with gA:
            total_collected = sum(r["amount"] for r in revs); st.metric(T("total_collected"), f"${total_collected:,.2f}")
            if revs: daily = pd.DataFrame(revs).groupby("date")["amount"].sum(); st.bar_chart(daily); st.caption("—")
            else: st.caption("—")
        with gB:
            st.metric("MRR", f"${revenue:,.2f}")
            counts = {p["name"]: sum(1 for u in users if get_plan(u)==k) for k,p in PLANS.items()}
            st.bar_chart(pd.DataFrame({"Abonnés": list(counts.values())}, index=list(counts.keys()))); st.caption("—")
        if revs: st.subheader(T("last_transactions")); st.dataframe(pd.DataFrame(revs[::-1]), use_container_width=True, hide_index=True)
    with tab_clients:
        st.dataframe(df_users, use_container_width=True, hide_index=True)
        st.download_button("CSV", df_users.to_csv(index=False).encode("utf-8"), file_name="clients.csv", mime="text/csv")
        st.markdown("---"); st.subheader(T("tab_clients"))
        if clients:
            target = st.selectbox("Client", list(clients.keys())); is_active = clients[target].get("active", True)
            a1,a2,a3,a4 = st.columns(4)
            with a1:
                if st.button("Suspendre/Activer", use_container_width=True): set_active(target, not is_active); st.rerun()
            with a2:
                if st.button("Réinit. mdp", use_container_width=True): st.session_state[f"reset_{target}"] = True
            with a3:
                plan_opts = ["free","basique","premium","premium_plus"]
                new_plan = st.selectbox("Plan (30 j)", plan_opts, index=plan_opts.index(get_plan(target)), format_func=lambda p: PLANS[p]["name"] if p != "free" else "Gratuit", key=f"plan_{target}")
                if st.button("Appliquer", use_container_width=True):
                    set_plan(target, new_plan, 30)
                    if new_plan != "free": record_revenue(target, new_plan, PLANS[new_plan]["monthly"], 30, "manuel")
                    st.rerun()
            with a4:
                if st.button("Supprimer", use_container_width=True):
                    if delete_user(target): clear_history(target); st.rerun()
            if st.session_state.get(f"reset_{target}"):
                with st.form(f"reset_form_{target}"):
                    new_pass = st.text_input(T("pwd_new"), type="password")
                    if st.form_submit_button(T("pwd_confirm")):
                        if reset_password(target, new_pass): st.session_state.pop(f"reset_{target}", None); st.success("✓"); st.rerun()
                        else: st.error("6 min.")
            st.subheader(f"Historique : {target}"); hist = get_history(target)
            if hist: st.dataframe(pd.DataFrame([{"Date":h["date"],"Vidéo":h["video_id"],"Langue":h["lang"],"Chunks":h["num_chunks"],"Mots":h["total_words"],"Temps (s)":h["processing_time"]} for h in hist]), use_container_width=True, hide_index=True)
            else: st.caption("—")
        else: st.info("—")
    with tab_create:
        with st.form("create_client"):
            new_u = st.text_input(T("username")); new_e = st.text_input("Email"); new_p = st.text_input(T("password"), type="password")
            if st.form_submit_button(T("register"), use_container_width=True):
                ok, msg = register_user(new_u, new_p, new_e, role="client")
                if ok: notify(new_u.strip().lower(), "spark", "Bienvenue !"); st.success(f"{msg}")
                else: st.error(f"{msg}")
    with tab_msgs:
        msgs = get_messages(); st.metric("Non lus", sum(1 for m in msgs if not m["read"]))
        if msgs:
            for m in msgs:
                with st.expander(f"[{m['urgency'].upper()}] {m['user']} — {m['subject']}"):
                    st.write(m["message"]); b1, b2 = st.columns(2)
                    with b1:
                        if st.button("Lu", key=f"read_{m['id']}"): mark_read(m['id']); st.rerun()
                    with b2:
                        if st.button("Suppr", key=f"del_{m['id']}"): delete_message(m['id']); st.rerun()
        else: st.caption("—")
    with tab_promo:
        st.subheader("Codes promo")
        with st.form("promo_form", clear_on_submit=True):
            p1, p2, p3, p4 = st.columns([2, 1, 1, 1.4])
            pc = p1.text_input("Code", placeholder="BIENVENUE20", max_chars=30)
            pp = p2.number_input("Remise %", min_value=1, max_value=90, value=20)
            pm = p3.number_input("Utilisations max (0 = illimité)", min_value=0, value=0)
            pe = p4.date_input("Expire le (optionnel)", value=None)
            if st.form_submit_button("Créer / mettre à jour", use_container_width=True):
                if pc.strip():
                    create_promo(pc, int(pp), int(pm), pe.isoformat() if pe else "")
                    st.success(f"Code {pc.strip().upper()} enregistré.")
                    st.rerun()
                else:
                    st.error("Saisissez un code.")
        try:
            promos = list_promos()
        except Exception:
            promos = []
            st.warning("Codes promo indisponibles pour le moment.")
        if promos:
            st.dataframe(pd.DataFrame([{"Code": p["code"], "Remise": f'{p["percent"]} %', "Utilisé": f'{p["uses"]}' + (f' / {p["max_uses"]}' if p["max_uses"] else ""),
                                        "Expire": p["expires"] or "—"} for p in promos]), use_container_width=True, hide_index=True)
            d1, d2 = st.columns([3, 1])
            to_del = d1.selectbox("Supprimer un code", [p["code"] for p in promos], key="promo_del_sel")
            if d2.button("Supprimer", key="promo_del_btn", use_container_width=True):
                delete_promo(to_del); st.rerun()
        else:
            st.caption("Aucun code promo.")
        st.markdown("---")
        st.subheader("Essais Premium 7 jours")
        try:
            trials = list_trials()
        except Exception:
            trials = []
        st.metric("Essais démarrés", len(trials))
        if trials:
            conv = sum(1 for t in trials if get_plan(t["user"]) != "free")
            st.caption(f"{conv} compte(s) avec une formule active parmi ceux ayant fait l'essai.")
            st.dataframe(pd.DataFrame([{"Utilisateur": t["user"], "Début": t["started"], "Plan actuel": PLANS[get_plan(t["user"])]["name"] if get_plan(t["user"]) != "free" else "Gratuit"} for t in trials]),
                         use_container_width=True, hide_index=True)
    with tab_subs:
        st.subheader("Attribuer une formule")
        st.caption("Offrir un plan, activer « à vie », prolonger ou mettre fin à une formule — pour un client ou pour vous-même.")
        _flash_msg = st.session_state.pop("_admin_flash", None)
        if _flash_msg:
            st.success(_flash_msg)
        _targets = list(users.keys())
        if _targets:
            _me = st.session_state.get("user")
            _idx = _targets.index(_me) if _me in _targets else 0
            sb_user = st.selectbox("Compte", _targets, index=_idx, key="sb_user",
                                   format_func=lambda x: f"{x} (admin)" if users[x].get("role") == "admin" else x)
            _cur_plan = get_plan(sb_user)
            _exp = users[sb_user].get("premium_expires")
            _cur_name = PLANS[_cur_plan]["name"] if _cur_plan != "free" else "Gratuit"
            if users[sb_user].get("role") == "admin":
                st.info("Compte administrateur : accès Premium+ permanent, quelle que soit la formule enregistrée.")
            elif _cur_plan != "free" and _exp:
                st.info(f"Formule actuelle : **{_cur_name}** — " + ("**à vie**" if is_lifetime(_exp) else f"jusqu'au **{str(_exp)[:10]}**"))
            else:
                st.info(f"Formule actuelle : **{_cur_name}**")
            plan_opts = ["free", "basique", "premium", "premium_plus"]
            s1, s2 = st.columns(2)
            sb_plan = s1.selectbox("Formule", plan_opts, index=plan_opts.index(_cur_plan), key="sb_plan",
                                   format_func=lambda p: PLANS[p]["name"] if p != "free" else "Gratuit")
            sb_dur = s2.selectbox("Durée", list(DURATIONS.keys()) + ["Personnalisé", "Jusqu'à une date"], index=1, key="sb_dur",
                                  disabled=(sb_plan == "free"))
            sb_custom, sb_until = 0, None
            if sb_plan != "free" and sb_dur == "Personnalisé":
                sb_custom = st.number_input("Nombre de jours", min_value=1, max_value=36500, value=45, key="sb_custom")
            if sb_plan != "free" and sb_dur == "Jusqu'à une date":
                sb_until = st.date_input("Jusqu'au", key="sb_until")
            o1, o2 = st.columns(2)
            sb_notify = o1.checkbox("Notifier l'utilisateur", value=True, key="sb_notify")
            sb_rev = o2.checkbox("Enregistrer comme revenu (paiement manuel)", value=False, key="sb_rev",
                                 disabled=(sb_plan == "free"), help="À cocher seulement si le client a réellement payé (Wave, Orange Money…).")
            sb_amount = 0.0
            if sb_rev and sb_plan != "free":
                sb_amount = st.number_input("Montant encaissé ($)", min_value=0.0, value=float(PLANS[sb_plan]["monthly"]), step=0.5, key="sb_amount")
            if st.button("Appliquer", key="sb_apply", type="primary", use_container_width=True):
                if sb_plan == "free":
                    set_plan(sb_user, "free", 0)
                    msg_u = "Votre formule a été remise sur Gratuit."
                    _flash = f"{sb_user} : formule Gratuit."
                else:
                    days = plan_days(sb_dur, int(sb_custom or 0), sb_until)
                    set_plan(sb_user, sb_plan, days)
                    life = days >= 36500
                    when = "à vie" if life else f"pour {days} jour(s)"
                    if sb_rev and sb_amount > 0:
                        record_revenue(sb_user, sb_plan, sb_amount, days, "manuel")
                    msg_u = f"La formule {PLANS[sb_plan]['name']} vous a été attribuée {when}."
                    _flash = f"{sb_user} : {PLANS[sb_plan]['name']} {when}."
                try:
                    reset_reminders(sb_user)       # nouvelle échéance → nouveaux rappels
                except Exception:
                    pass
                if sb_notify:
                    notify(sb_user, "card", msg_u)
                try:
                    from src.ui import fast as _fast_admin
                    _fast_admin.clear()
                except Exception:
                    pass
                st.session_state["_admin_flash"] = _flash
                st.rerun()          # recharge les données : tableau, formule actuelle, compteurs
            st.markdown("---")
            st.caption("Outils de test")
            t1, t2 = st.columns(2)
            if t1.button("Simuler « expire demain »", key="sb_sim", use_container_width=True,
                         help="Met la formule actuelle (si payante) à 1 jour et efface les rappels, pour tester la notification."):
                if _cur_plan == "free":
                    st.warning("Ce compte n'a pas de formule payante à raccourcir.")
                else:
                    set_plan(sb_user, _cur_plan, 1); reset_reminders(sb_user)
                    st.session_state["_admin_flash"] = "Expiration fixée à demain. Reconnectez ce compte pour voir le rappel."
                    try:
                        from src.ui import fast as _fast_admin
                        _fast_admin.clear()
                    except Exception:
                        pass
                    st.rerun()
            if t2.button("Effacer les rappels envoyés", key="sb_rst", use_container_width=True):
                reset_reminders(sb_user); st.success("Rappels effacés.")
        else:
            st.info("Aucun compte.")
    with tab_ref:
        from src.ui.referral_panel import render_referral_admin
        render_referral_admin()
    with tab_soc:
        from src.pages.social_page import render_social_admin
        render_social_admin()
    with tab_help:
        from src.ui.help_assistant import render_help_admin
        render_help_admin()
    render_footer(compact=True)