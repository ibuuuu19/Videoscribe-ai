import importlib
from datetime import datetime, timedelta
import pytest


@pytest.fixture
def rf(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("DATABASE_URL", raising=False)
    from src import referral
    importlib.reload(referral)
    users = {u: {"plan": "free", "premium_expires": None, "role": "client"} for u in ["alice", "bob", "carl", "dan", "eve"]}
    users["root"] = {"plan": "free", "premium_expires": None, "role": "admin"}
    calls, notes = [], []

    def set_plan(u, plan, days):
        calls.append((u, plan, days))
        users[u]["plan"] = plan
        users[u]["premium_expires"] = (datetime.now() + timedelta(days=days)).isoformat()
        return True
    monkeypatch.setattr(referral, "_list_users", lambda: users)
    monkeypatch.setattr(referral, "_set_plan", set_plan)
    monkeypatch.setattr(referral, "_notify", lambda u, i, t: notes.append((u, t)))
    monkeypatch.setattr(referral, "_own_code", lambda u: u.upper() + "202610")
    referral.users, referral.calls, referral.notes = users, calls, notes
    return referral


def test_register_rules(rf):
    assert rf.register_referral("ALICE202610", "bob") == (True, "alice")
    assert rf.register_referral("ALICE202610", "bob")[0] is False            # déjà parrainé
    assert rf.register_referral("ALICE202610", "alice")[0] is False          # auto-parrainage
    assert rf.register_referral("NOPE", "carl")[0] is False
    assert rf.counts("alice") == {"signups": 1, "active": 0, "pending": 1, "days": 0}


def test_activation_credits_once(rf):
    rf.register_referral("alice202610", "bob")                               # insensible à la casse
    assert rf.mark_active("bob")["referrer"] == "alice"
    assert rf.calls == [("alice", "basique", 3)]
    assert rf.mark_active("bob") == {}                                       # idempotent
    assert rf.counts("alice")["active"] == 1 and rf.counts("alice")["days"] == 3
    assert rf.mark_active("carl") == {}                                      # sans parrain


def test_grant_never_downgrades_and_extends(rf):
    rf.users["alice"].update(plan="premium_plus", premium_expires=(datetime.now() + timedelta(days=10)).isoformat())
    rf.register_referral("ALICE202610", "bob"); rf.mark_active("bob")
    u, plan, days = rf.calls[-1]
    assert plan == "premium_plus" and 12 <= days <= 14                        # ~10 j restants + 3
    assert rf.grant_days("root", "premium", 5) is False                       # admin ignoré
    rf.users["dan"].update(plan="premium", premium_expires=(datetime.now() + timedelta(days=36000)).isoformat())
    assert rf.grant_days("dan", "premium_plus", 30) is False                  # déjà à vie


def test_tiers_auto_and_manual(rf):
    rf.set_tiers([{"key": "b", "name": "B", "threshold": 2, "plan": "premium", "days": 15, "auto": True},
                  {"key": "o", "name": "O", "threshold": 3, "plan": "premium_plus", "days": 30, "auto": False}])
    for n in ("bob", "carl", "dan"):
        rf.register_referral("ALICE202610", n); rf.mark_active(n)
    assert "b" in rf.granted("alice")                                         # auto accordé une fois
    assert [(u, t["key"]) for u, t in rf.pending_rewards()] == [("alice", "o")]
    assert rf.grant_reward("alice", "o", "root") is True
    assert rf.grant_reward("alice", "o", "root") is False                     # pas de double récompense
    assert rf.pending_rewards() == []
    p = rf.progress(3)
    assert p["current"]["key"] == "o" and p["next"] is None


def test_daily_cap_flags(rf, monkeypatch):
    monkeypatch.setattr(rf, "MAX_PER_DAY", 2)
    for u in ("bob", "carl", "dan"):
        rf.register_referral("ALICE202610", u)
    assert rf.counts("alice")["signups"] == 2
    assert [r["referee"] for r in rf.flagged()] == ["dan"]
    assert rf.mark_active("dan") == {}                                        # signalé : ne crédite rien
    assert rf.unflag("dan") and rf.counts("alice")["signups"] == 3


def test_alias_and_leaderboard(rf):
    assert rf.set_alias("ibuuuu-vip", "alice") == (True, "IBUUUU-VIP")
    assert rf.set_alias("x", "alice")[0] is False and rf.set_alias("abcd", "ghost")[0] is False
    assert rf.register_referral("ibuuuu-vip", "bob") == (True, "alice")
    rf.mark_active("bob")
    assert rf.leaderboard()[0] == {"user": "alice", "signups": 1, "active": 1, "tier": "—"}
    rf.delete_alias("IBUUUU-VIP"); assert rf.resolve_code("IBUUUU-VIP") == ""
    assert rf.recent("alice")[0][0] == "bo***"