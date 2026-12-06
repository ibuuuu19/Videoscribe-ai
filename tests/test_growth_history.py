"""Tests automatiques : essai 7 jours, codes promo, dossiers d'historique (mode fichier).
Lancer depuis la racine du projet :  python -m pytest tests -q
"""
import sys
import types
from pathlib import Path

import pytest


@pytest.fixture()
def env(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "data").mkdir()
    monkeypatch.delenv("DATABASE_URL", raising=False)
    calls = []
    um = types.ModuleType("src.user_manager")
    um.set_plan = lambda u, p, d: calls.append((u, p, d))
    monkeypatch.setitem(sys.modules, "src.user_manager", um)
    for m in ("src.growth", "src.history_manager"):
        sys.modules.pop(m, None)
    import src.growth as g
    import src.history_manager as h
    monkeypatch.setattr(g, "_FILE", Path("data") / "growth.json")
    return g, h, calls


def test_trial_once_per_account(env):
    g, _, calls = env
    assert g.start_trial("a", "free")[0] is True
    assert g.start_trial("a", "free")[0] is False
    assert g.start_trial("b", "premium")[0] is False
    assert calls == [("a", "premium", 7)]


def test_promo_rules(env):
    g, _, _ = env
    g.create_promo("bienvenue 20", 20, max_uses=1)
    assert g.check_promo("BIENVENUE20", "a")[:2] == (True, 20)
    assert g.check_promo("nope")[0] is False
    assert g.consume_promo("BIENVENUE20", "a") is True
    assert g.check_promo("BIENVENUE20", "c")[0] is False        # épuisé
    assert g.apply_discount(4.99, 20) == 3.99
    g.create_promo("OLD", 10, expires="2020-01-01")
    assert g.check_promo("OLD")[1:] == (0, "Ce code a expiré.")


def test_discount_bounds(env):
    g, _, _ = env
    assert g.apply_discount(10, 0) == 10
    assert g.apply_discount(10, 150) == 0


def test_history_folder_roundtrip(env):
    _, h, _ = env
    h.save_analysis("u", {"video_id": "a", "date": "01/01/2026 10:00"})
    assert h.set_folder("u", "a", "01/01/2026 10:00", "Cours") is True
    assert h.get_history("u")[0]["folder"] == "Cours"
    assert h.set_folder("u", "a", "01/01/2026 10:00", "") is True
    assert "folder" not in h.get_history("u")[0]
    assert h.set_folder("u", "zz", "x", "F") is False


def test_reminder_stages(env):
    g, _, _ = env
    from datetime import datetime, timedelta
    now = datetime(2026, 12, 6, 10, 0)
    iso = lambda d: (now + timedelta(days=d)).isoformat()
    assert g.reminder_stage({"plan": "free"}, now)[0] is None
    assert g.reminder_stage({"plan": "premium", "premium_expires": iso(10)}, now)[0] is None
    assert g.reminder_stage({"plan": "premium", "premium_expires": iso(2)}, now)[0] == "d3"
    assert g.reminder_stage({"plan": "premium", "premium_expires": iso(-1)}, now)[0] == "expired"
    assert g.reminder_stage({"plan": "premium", "premium_expires": iso(-30)}, now)[0] is None


def test_reminders_sent_once(env, monkeypatch):
    g, _, _ = env
    from datetime import datetime, timedelta
    sent = []
    nm = types.ModuleType("src.notification_manager")
    nm.notify = lambda u, i, t: sent.append((u, t))
    monkeypatch.setitem(sys.modules, "src.notification_manager", nm)
    monkeypatch.setattr(g, "send_expiry_email", lambda *a: True)
    info = {"plan": "premium", "premium_expires": (datetime.now() + timedelta(days=2)).isoformat(), "email": "a@b.c"}
    assert g.run_reminders("a", info) == "d3"
    assert g.run_reminders("a", info) == ""          # pas de doublon
    assert len(sent) == 1 and "jour" in sent[0][1]


def test_promo_admin_list_and_delete(env):
    g, _, _ = env
    g.create_promo("A1", 10)
    g.create_promo("B2", 30, max_uses=5)
    assert [p["code"] for p in g.list_promos()] == ["A1", "B2"]
    assert g.delete_promo("a1") is True
    assert g.delete_promo("a1") is False
    g.start_trial("zed", "free")
    assert [t["user"] for t in g.list_trials()] == ["zed"]


def test_plan_days_and_lifetime(env):
    g, _, _ = env
    from datetime import date, datetime, timedelta
    assert g.plan_days("À vie") == 36500
    assert g.plan_days("1 an") == 365
    assert g.plan_days("Personnalisé", 45) == 45
    assert g.plan_days("Personnalisé", 0) == 1
    now = datetime(2026, 12, 6, 10, 0)
    assert g.plan_days("Jusqu'à une date", until=date(2026, 12, 16), now=now) == 11
    assert g.is_lifetime((datetime.now() + timedelta(days=36500)).isoformat()) is True
    assert g.is_lifetime((datetime.now() + timedelta(days=30)).isoformat()) is False
    assert g.is_lifetime(None) is False


def test_reset_reminders(env, monkeypatch):
    g, _, _ = env
    assert g._mark_once("a", "d3:2026-12-10") is True
    assert g._mark_once("a", "d3:2026-12-10") is False
    g.reset_reminders("a")
    assert g._mark_once("a", "d3:2026-12-10") is True