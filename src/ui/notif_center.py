"""
Centre de notifications : bannière dans l'app, son, compteur dans le titre de l'onglet, réglages.

  • `render_notif_center(user)`  : à appeler UNE fois par exécution (remplace `notif_feedback()` dans app.py).
        – affiche la bannière + joue le son pour les nouvelles notifications (selon les préférences) ;
        – met à jour le titre de l'onglet « (n) VideoScribe AI » ;
        – sonde la base toutes les 30 s (fragment) : une nouvelle notification déclenche un rafraîchissement.
  • `render_notif_settings(user)` : panneau de réglages (page Notifications).

Le son est généré par WebAudio (aucun fichier). Les navigateurs exigent un premier clic sur la page avant d'autoriser le son.
"""

import html
import json
import re

import streamlit as st
import streamlit.components.v1 as components

from src import notif_prefs as npf  # type: ignore[import-not-found]
from src.ui.i18n_new import TN  # type: ignore[import-not-found]

POLL = "30s"

# Moteur JS installé UNE fois dans la page parente (bannière + son + titre) ; chaque appel ne fait que l'invoquer.
_ENGINE = r"""
(function(){
 var P = window.parent, D = P.document;
 if (!P.__vsNf) {
  var st = D.createElement('style'); st.id = 'vs-nf-css';
  st.textContent = '#vs-nf-wrap{position:fixed;top:14px;right:14px;z-index:1000010;display:flex;flex-direction:column;gap:10px;width:min(360px,calc(100vw - 28px));pointer-events:none}'
   + '.vs-nf{pointer-events:auto;display:flex;gap:12px;align-items:flex-start;padding:13px 14px;border-radius:16px;background:rgba(15,26,46,.96);color:#F8FAFC;border:1px solid rgba(255,255,255,.14);box-shadow:0 18px 44px rgba(0,0,0,.38);cursor:pointer;backdrop-filter:blur(14px);transform:translateX(120%);opacity:0;transition:transform .35s cubic-bezier(.2,.9,.3,1.1),opacity .3s ease;font-family:inherit}'
   + '.vs-nf.in{transform:none;opacity:1}'
   + '.vs-nf .i{flex:none;width:34px;height:34px;border-radius:11px;display:flex;align-items:center;justify-content:center;background:linear-gradient(135deg,var(--vs-acc,#2E6DB4),#6D5BD0)}'
   + '.vs-nf .i svg{width:18px;height:18px;stroke:#fff;fill:none;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}'
   + '.vs-nf .t{flex:1;min-width:0;font-size:.9rem;line-height:1.4;font-weight:600;word-break:break-word}'
   + '.vs-nf .t small{display:block;font-size:.7rem;font-weight:800;letter-spacing:.08em;text-transform:uppercase;opacity:.65;margin-bottom:2px}'
   + '.vs-nf .x{flex:none;background:none;border:0;color:#fff;opacity:.6;font-size:18px;line-height:1;cursor:pointer;padding:0 2px}'
   + '@media(max-width:768px){#vs-nf-wrap{top:76px}}';
  D.head.appendChild(st);
  var wrap = D.createElement('div'); wrap.id = 'vs-nf-wrap'; D.body.appendChild(wrap);
  var ctx = null;
  function audio(){ try{ var C = P.AudioContext || P.webkitAudioContext; if(!ctx && C) ctx = new C(); if(ctx && ctx.state==='suspended') ctx.resume(); }catch(e){} return ctx; }
  ['click','keydown','touchstart'].forEach(function(ev){ D.addEventListener(ev, audio, {once:false, passive:true}); });
  var TONES = {pop:[[880,0,.09],[1320,.09,.12]], chime:[[1046,0,.16],[1568,.14,.26]], soft:[[660,0,.22]]};
  function play(tone, vol){
   var c = audio(); if(!c || c.state!=='running') return;
   (TONES[tone]||TONES.pop).forEach(function(n){
     var o=c.createOscillator(), g=c.createGain(), t=c.currentTime+n[1];
     o.type='sine'; o.frequency.value=n[0];
     g.gain.setValueAtTime(0.0001,t); g.gain.exponentialRampToValueAtTime(Math.max(.001,vol/100*.4),t+.02); g.gain.exponentialRampToValueAtTime(.0001,t+n[2]);
     o.connect(g); g.connect(c.destination); o.start(t); o.stop(t+n[2]+.02);
   });
  }
  function go(){ var q=['.st-key-nav_notifs button','.st-key-mt_bell button']; for(var i=0;i<q.length;i++){ var b=D.querySelector(q[i]); if(b){ b.click(); return; } } }
  function banner(items, more){
   items.forEach(function(it, k){ setTimeout(function(){
     var el=D.createElement('div'); el.className='vs-nf';
     el.innerHTML='<div class="i"><svg viewBox="0 0 24 24"><path d="M6 9a6 6 0 0 1 12 0c0 6 2.5 7.5 2.5 7.5h-17S6 15 6 9z"/><path d="M10 20a2 2 0 0 0 4 0"/></svg></div><div class="t"><small></small><span></span></div><button class="x" aria-label="x">×</button>';
     el.querySelector('small').textContent = it.title; el.querySelector('span').textContent = it.text;
     function close(){ el.classList.remove('in'); setTimeout(function(){ el.remove(); }, 380); }
     el.addEventListener('click', function(e){ if(e.target.className==='x'){ close(); } else { close(); go(); } });
     wrap.appendChild(el); requestAnimationFrame(function(){ el.classList.add('in'); }); setTimeout(close, 7000);
   }, k*220); });
   if(more){ setTimeout(function(){ var el=D.createElement('div'); el.className='vs-nf'; el.innerHTML='<div class="t"><span></span></div>'; el.querySelector('span').textContent=more;
     el.addEventListener('click', function(){ el.remove(); go(); }); wrap.appendChild(el); requestAnimationFrame(function(){ el.classList.add('in'); }); setTimeout(function(){ el.remove(); }, 7000); }, items.length*220); }
  }
  function title(n, on){
   if(!P.__vsBase){ P.__vsBase = D.title.replace(/^\(\d+\+?\)\s*/, ''); }
   D.title = (on && n>0 ? '('+(n>9?'9+':n)+') ' : '') + P.__vsBase;
  }
  function os(items, silent, force){
   try{
    var N = P.Notification; if(!N || N.permission!=='granted') return;
    if(!force && !D.hidden) return;          // onglet visible : la bannière suffit
    var ic = D.querySelector('link[rel~="icon"]');
    items.forEach(function(it){
     var n = new N(it.title, {body: it.text, tag: 'vs-nf-'+(it.id||Math.random()), silent: !!silent, icon: ic ? ic.href : undefined});
     n.onclick = function(){ try{ P.focus(); }catch(e){} go(); n.close(); };
     setTimeout(function(){ try{ n.close(); }catch(e){} }, 12000);
    });
   }catch(e){}
  }
  P.__vsNf = {play:play, banner:banner, title:title, os:os};
 }
})();
"""


def _plain(text: str) -> str:
    return re.sub(r"[*_`]", "", str(text)).strip()[:220]


def _js(payload: dict) -> None:
    code = ("<script>" + _ENGINE + "(function(){var P=window.parent;var a=" + json.dumps(payload, ensure_ascii=False) + ";"
            "try{ if(a.acc) P.document.documentElement.style.setProperty('--vs-acc',a.acc);"
            "P.__vsNf.title(a.unread,a.title);"
            "if(a.items&&a.items.length){ if(a.banner) P.__vsNf.banner(a.items,a.more); if(a.sound) P.__vsNf.play(a.tone,a.volume); if(a.browser) P.__vsNf.os(a.items,!a.sound,false); }"
            "if(a.test){ P.__vsNf.play(a.tone,a.volume); P.__vsNf.banner([{title:a.testTitle,text:a.testText}],''); if(a.browser) P.__vsNf.os([{title:a.testTitle,text:a.testText}],!a.sound,true); }"
            "}catch(e){}})();</script>")
    components.html(code, height=0, width=0)


def _raw_notifs(user: str) -> list:
    try:
        from src.notification_manager import get_notifications  # type: ignore[import-not-found]
        return get_notifications(user) or []
    except Exception:
        return []


def _fresh(user: str, notifs: list) -> list:
    last = st.session_state.get("last_notif_id", 0)
    fresh = [n for n in notifs if n["id"] > last]
    if fresh:
        st.session_state["last_notif_id"] = max(n["id"] for n in fresh)
    return sorted(fresh, key=lambda n: n["id"])


@st.fragment(run_every=POLL)
def _poll(user: str) -> None:
    """Sondage léger : si une notification est arrivée, on relance l'application pour l'afficher (bannière + son + badge)."""
    notifs = _raw_notifs(user)
    last = st.session_state.get("last_notif_id", 0)
    if any(n["id"] > last for n in notifs):
        st.rerun()


def render_notif_center(user: str, unread: int | None = None, notifs: list | None = None) -> None:
    if not user or st.session_state.get("role") == "visiteur":
        return
    S = st.session_state
    prefs = npf.get_prefs(user)
    notifs = notifs if notifs is not None else _raw_notifs(user)
    if "last_notif_id" not in S:
        S["last_notif_id"] = max((n["id"] for n in notifs), default=0)
    fresh = _fresh(user, notifs)
    alerts = [n for n in fresh if npf.should_alert(prefs, n)]
    if unread is None:
        unread = sum(1 for n in notifs if not n.get("read"))
    shown = alerts[-3:]
    more = ""
    if len(alerts) > 3:
        more = TN("n_nt_more", n=len(alerts) - 3)
    _js({
        "unread": int(unread), "title": bool(prefs["title"]), "banner": bool(prefs["banner"]), "sound": bool(prefs["sound"]), "browser": bool(prefs["browser"]),
        "tone": prefs["tone"], "volume": prefs["volume"], "acc": S.get("cfg_accent", "#2E6DB4"), "more": more,
        "items": [{"id": n["id"], "title": TN("n_nt_new"), "text": _plain(n.get("text", ""))} for n in shown],
    })
    _poll(user)


# ───────────── réglages ─────────────
def render_notif_settings(user: str) -> None:
    prefs = npf.get_prefs(user)
    with st.expander(TN("n_nt_settings"), icon=":material/settings:"):
        with st.form("nt_form"):
            c1, c2, c3, c4 = st.columns(4)
            banner = c1.toggle(TN("n_nt_banner"), value=prefs["banner"], key="nt_banner")
            sound = c2.toggle(TN("n_nt_sound"), value=prefs["sound"], key="nt_sound")
            tt = c3.toggle(TN("n_nt_title"), value=prefs["title"], key="nt_title")
            browser = c4.toggle(TN("n_nt_browser"), value=prefs["browser"], key="nt_browser")
            d1, d2 = st.columns(2)
            tone = d1.selectbox(TN("n_nt_tone"), list(npf.TONES), index=list(npf.TONES).index(prefs["tone"]), key="nt_tone",
                                format_func=lambda t: TN(f"n_nt_tone_{t}"))
            vol = d2.slider(TN("n_nt_volume"), 0, 100, prefs["volume"], key="nt_vol")
            st.markdown("**" + TN("n_nt_cats") + "**")
            cc = st.columns(4)
            cats = {c: cc[i].checkbox(TN(f"n_nt_cat_{c}"), value=prefs["cats"].get(c, True), key=f"nt_cat_{c}") for i, c in enumerate(npf.CATS)}
            q = prefs["quiet"]
            qa, qb, qc = st.columns([1.4, 1, 1])
            qon = qa.toggle(TN("n_nt_quiet"), value=q["on"], key="nt_quiet")
            qs = qb.text_input(TN("n_nt_from"), value=q["start"], max_chars=5, key="nt_qs")
            qe = qc.text_input(TN("n_nt_to"), value=q["end"], max_chars=5, key="nt_qe")
            s1, s2 = st.columns(2)
            save = s1.form_submit_button(TN("n_nt_save"), type="primary", use_container_width=True)
            test = s2.form_submit_button(TN("n_nt_test"), use_container_width=True)
        if save or test:
            ok = all(re.fullmatch(r"\d{1,2}:\d{2}", x or "") for x in (qs, qe))
            new = {"banner": banner, "sound": sound, "title": tt, "browser": browser, "tone": tone, "volume": int(vol), "cats": cats,
                   "quiet": {"on": bool(qon), "start": qs if ok else q["start"], "end": qe if ok else q["end"]}}
            if save:
                npf.set_prefs(user, new)
                st.success(TN("n_nt_saved") if ok else TN("n_nt_saved_time"))
            if test:
                _js({"unread": 0, "title": False, "browser": browser, "sound": sound, "tone": tone, "volume": int(vol), "acc": st.session_state.get("cfg_accent", "#2E6DB4"),
                     "test": True, "testTitle": TN("n_nt_new"), "testText": TN("n_nt_test_text")})
        _perm_button()
        st.caption(TN("n_nt_sound_hint") + " " + TN("n_nt_browser_hint"))


def _perm_button() -> None:
    """Bouton d'autorisation des notifications du navigateur. Le clic a lieu DANS la page : c'est ce qui permet d'afficher la demande."""
    lab = {k: TN(k) for k in ("n_nt_perm_btn", "n_nt_perm_granted", "n_nt_perm_denied", "n_nt_perm_unsupported", "n_nt_perm_default")}
    acc = st.session_state.get("cfg_accent", "#2E6DB4")
    components.html(f"""<style>body{{margin:0;font-family:system-ui,sans-serif}}
      button{{cursor:pointer;border:0;border-radius:12px;padding:10px 16px;font-weight:700;color:#fff;background:{acc}}}
      button[disabled]{{opacity:.55;cursor:default}} span{{margin-left:12px;font-size:.85rem;color:#64748B;font-weight:600}}</style>
      <button id="b">{html.escape(lab['n_nt_perm_btn'])}</button><span id="s"></span>
      <script>
      var L={json.dumps(lab, ensure_ascii=False)}, P=window.parent, b=document.getElementById('b'), s=document.getElementById('s');
      function show(){{ var N=P.Notification;
        if(!N){{ b.disabled=true; s.textContent=L.n_nt_perm_unsupported; return; }}
        if(N.permission==='granted'){{ b.disabled=true; s.textContent='✓ '+L.n_nt_perm_granted; }}
        else if(N.permission==='denied'){{ b.disabled=true; s.textContent=L.n_nt_perm_denied; }}
        else {{ b.disabled=false; s.textContent=L.n_nt_perm_default; }} }}
      b.onclick=function(){{ try{{ var r=P.Notification.requestPermission(function(){{ show(); }}); if(r&&r.then) r.then(show); }}catch(e){{}} }};
      show();
      </script>""", height=54)