"""
Flashcards & révision espacée — interface.

    from src.ui.flashcards_ui import render_flashcards, render_review_page
    render_flashcards(data, tier, user, header=False)   # dans l'onglet Studio d'une analyse
    render_review_page(user, tier)                       # page « Révision » (cartes dues de tous les paquets)
"""

import streamlit as st

from src import flashcards as fc  # type: ignore[import-not-found]
from src.ui.i18n_new import TN  # type: ignore[import-not-found]
from src.ui.llm_tools import ask_json  # type: ignore[import-not-found]
from src.ui.widget_fix import apply_widget_fix  # type: ignore[import-not-found]

_SYS = (
    "Tu crées des flashcards d'étude à partir de notes de cours. Réponds UNIQUEMENT en JSON : "
    '{"cards":[{"q":"question courte et précise","a":"réponse claire en 1 à 3 phrases"}]}. '
    "Langue : @LANG@. Une idée par carte, pas de doublons, uniquement des faits présents dans les notes, rien d'inventé."
)


def _notes(result: dict, limit: int = 9000) -> str:
    notes = result.get("notes") or []
    if isinstance(notes, str):
        notes = [notes]
    return "\n".join(f"- {n}" for n in notes if n)[:limit]


def _generate(result: dict, tier: int, user: str) -> bool:
    n = min(fc.CARD_LIMIT.get(tier, 0), 25)
    d = ask_json(_SYS.replace("@LANG@", TN("n_mx_lang")), TN("n_fc_prompt", n=n, notes=_notes(result)), quality=False)
    cards = [c for c in (d or {}).get("cards", []) if isinstance(c, dict) and c.get("q") and c.get("a")]
    if len(cards) < 3:
        return False
    fc.save_deck(user, result.get("video_id", "x"), result.get("title", ""), cards, tier)
    return True


# ───────────── session de révision ─────────────
def _log(user: str, vid: str | None, good: int, total: int) -> None:
    try:
        from src.study_log import log_study  # type: ignore[import-not-found]
        log_study(user, "quiz", vid or "", good, total)
    except Exception:
        pass


def review_session(user: str, key: str, video_id: str | None = None) -> None:
    S = st.session_state
    ss = S.get(key)
    if ss is None:
        queue = fc.due_cards(user, video_id)
        if not queue:
            st.success("🎉 " + TN("n_fc_none_due"))
            return
        if st.button(TN("n_fc_start", n=len(queue)), key=f"{key}_go", type="primary", use_container_width=True):
            S[key] = {"q": [(v, c["id"]) for v, _t, c in queue], "i": 0, "show": False, "good": 0, "done": 0}
            st.rerun()
        return
    total = len(ss["q"])
    if ss["i"] >= total:
        st.success("🏁 " + TN("n_fc_end", good=ss["good"], total=total))
        if st.button(TN("n_fc_again"), key=f"{key}_re"):
            _log(user, video_id, ss["good"], total)
            del S[key]
            st.rerun()
        return
    vid, cid = ss["q"][ss["i"]]
    deck = fc.get_deck(user, vid) or {}
    card = next((c for c in deck.get("cards", []) if c["id"] == cid), None)
    if not card:
        ss["i"] += 1
        st.rerun()
        return
    st.progress(ss["i"] / total, text=f"{ss['i'] + 1} / {total} · {deck.get('title', '')[:50]}")
    with st.container(border=True, key=f"{key}_card"):
        st.markdown(f"#### {card['q']}")
        if ss["show"]:
            st.markdown("---")
            st.markdown(card["a"])
    if not ss["show"]:
        if st.button(TN("n_fc_show"), key=f"{key}_show", type="primary", use_container_width=True):
            ss["show"] = True
            st.rerun()
        return
    labels = [TN("n_fc_g0"), TN("n_fc_g1"), TN("n_fc_g2"), TN("n_fc_g3")]
    cols = st.columns(4)
    for g, (col, lab) in enumerate(zip(cols, labels)):
        if col.button(lab, key=f"{key}_g{g}", use_container_width=True):
            fc.review(user, vid, cid, g)
            ss["good"] += 1 if g >= 2 else 0
            ss["i"] += 1
            ss["show"] = False
            if ss["i"] >= total:
                _log(user, video_id, ss["good"], total)
            st.rerun()


# ───────────── dans l'analyse ─────────────
def render_flashcards(result: dict, tier: int, user: str = "", header: bool = True) -> None:
    if not result or not user:
        return
    apply_widget_fix()
    if header:
        st.markdown("### 🗂️ " + TN("n_fc_title"))
    if tier < 1:
        st.info("🔒 " + TN("n_fc_locked"))
        return
    vid = result.get("video_id", "x")
    deck = fc.get_deck(user, vid)
    if not deck:
        st.caption(TN("n_fc_intro", n=min(fc.CARD_LIMIT.get(tier, 0), 25)))
        if st.button(TN("n_fc_generate"), key=f"fcg_{vid}", type="primary", use_container_width=True):
            with st.spinner(TN("n_fc_busy")):
                ok = _generate(result, tier, user)
            if ok:
                st.rerun()
            else:
                st.error(TN("n_fc_fail"))
        return
    s = fc.deck_stats(deck)
    c1, c2, c3 = st.columns(3)
    c1.metric(TN("n_fc_total"), s["total"])
    c2.metric(TN("n_fc_due"), s["due"])
    c3.metric(TN("n_fc_learned"), s["learned"])
    review_session(user, f"fcs_{vid}", vid)
    with st.expander(TN("n_fc_all", n=s["total"])):
        for c in deck["cards"]:
            st.markdown(f"**{c['q']}**  \n{c['a']}")
    b1, b2 = st.columns(2)
    if b1.button(TN("n_fc_regen"), key=f"fcr_{vid}", use_container_width=True):
        with st.spinner(TN("n_fc_busy")):
            ok = _generate(result, tier, user)
        st.session_state.pop(f"fcs_{vid}", None)
        st.rerun() if ok else st.error(TN("n_fc_fail"))
    if b2.button(TN("n_fc_delete"), key=f"fcd_{vid}", use_container_width=True):
        fc.delete_deck(user, vid)
        st.session_state.pop(f"fcs_{vid}", None)
        st.rerun()


# ───────────── page « Révision » ─────────────
def render_review_page(user: str, tier: int = 0) -> None:
    apply_widget_fix()
    st.markdown("## 🗂️ " + TN("n_fc_page"))
    try:
        from src.ui.help_assistant import render_help_hint  # type: ignore[import-not-found]
        render_help_hint("revision")
    except Exception:
        pass
    if tier < 1:
        st.info("🔒 " + TN("n_fc_locked"))
        return
    decks = fc.list_decks(user)
    if not decks:
        st.info(TN("n_fc_nodeck"))
        return
    tot = sum(fc.deck_stats(d)["total"] for d in decks)
    due = sum(fc.deck_stats(d)["due"] for d in decks)
    c1, c2, c3 = st.columns(3)
    c1.metric(TN("n_fc_decks"), len(decks))
    c2.metric(TN("n_fc_total"), tot)
    c3.metric(TN("n_fc_due"), due)
    review_session(user, "fcs_all", None)
    st.markdown("#### " + TN("n_fc_decks"))
    for d in sorted(decks, key=lambda d: -fc.deck_stats(d)["due"]):
        s = fc.deck_stats(d)
        st.markdown(f"- **{d.get('title') or d['video_id']}** — {TN('n_fc_line', total=s['total'], due=s['due'])}")