import importlib
from datetime import date, timedelta
import pytest


@pytest.fixture
def env(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("DATABASE_URL", raising=False)
    from src import docstore, flashcards, social
    for m in (docstore, flashcards, social):
        importlib.reload(m)
    users = {u: {} for u in ["alice", "bob", "carl"]}
    notes = []
    monkeypatch.setattr(social, "_list_users", lambda: users)
    monkeypatch.setattr(social, "_notify", lambda u, i, t: notes.append((u, t)))
    return flashcards, social, notes


def test_schedule(env):
    fl, _, _ = env
    c = fl._new_card("Q ?", "A")
    c1 = fl.schedule(c, 2)
    assert c1["interval"] == 1 and c1["reps"] == 1
    c2 = fl.schedule(c1, 3)
    assert c2["interval"] == 6 and c2["due"] == (date.today() + timedelta(days=6)).isoformat()
    c3 = fl.schedule(c2, 0)
    assert c3["reps"] == 0 and c3["interval"] == 0 and c3["ease"] < c2["ease"]
    assert fl.is_due(c3)


def test_deck_limit_and_progress(env):
    fl, _, _ = env
    cards = [{"q": f"Question {i}", "a": f"R{i}"} for i in range(40)]
    d = fl.save_deck("alice", "v1", "T", cards, tier=1)
    assert len(d["cards"]) == 10
    cid = d["cards"][0]["id"]
    assert fl.review("alice", "v1", cid, 3)
    assert fl.deck_stats(fl.get_deck("alice", "v1"))["due"] == 9
    d2 = fl.save_deck("alice", "v1", "T", cards, tier=1)       # régénération : la progression est conservée
    assert next(c for c in d2["cards"] if c["id"] == cid)["reps"] == 1
    assert fl.total_due("alice") == 9 and fl.total_due("bob") == 0
    assert len(fl.due_cards("alice", "v1")) == 9


def rec(v="v1"):
    return {"video_id": v, "title": "Titre", "lang": "fr", "notes": ["a", "b"], "keywords": ["Maths", "algèbre"]}


def test_share_rules(env):
    _, so, _ = env
    assert so.share_post("alice", 0, rec("v1")) == (True, "ok")
    assert so.share_post("alice", 0, rec("v1")) == (False, "already")
    assert so.share_post("alice", 0, {"video_id": "x", "notes": []}) == (False, "empty")
    for i in (2, 3):
        assert so.share_post("alice", 0, rec(f"v{i}"))[0]
    assert so.share_post("alice", 0, rec("v9")) == (False, "limit")
    assert so.share_post("alice", 1, rec("v9"))[0]                    # payant : illimité
    assert "maths" in so.top_tags()
    assert len(so.feed(query="titre")) == 4 and so.feed(tag="#algèbre")


def test_likes_comments_reports(env):
    _, so, notes = env
    so.share_post("alice", 1, rec())
    pid = so.my_posts("alice")[0]["id"]
    assert so.toggle_like("bob", pid) is True and so.toggle_like("bob", pid) is False
    assert so.add_comment("bob", pid, "Super !") == (True, "ok")
    assert so.add_comment("bob", pid, " ") == (False, "empty")
    cid = so.get_post(pid)["comments"][0]["id"]
    assert not so.delete_comment("carl", pid, cid)
    assert so.delete_comment("alice", pid, cid)                       # l'auteur modère chez lui
    assert not so.report("alice", pid)                                # pas d'auto-signalement
    so.report("bob", pid); so.report("bob", pid); so.report("carl", pid)
    assert len(so.get_post(pid)["reports"]) == 2 and not so.get_post(pid)["hidden"]
    so.report("dan", pid)
    assert so.get_post(pid)["hidden"] and so.feed() == []
    so.restore(pid)
    assert len(so.feed()) == 1
    assert any(u == "alice" for u, _ in notes)


def test_friends(env):
    _, so, _ = env
    assert so.send_request("alice", "alice") == "self"
    assert so.send_request("alice", "zed") == "unknown"
    assert so.send_request("alice", "bob") == "sent"
    assert so.send_request("alice", "bob") == "exists"
    assert so.relation("bob", "alice") == "incoming"
    assert so.accept("bob", "alice")
    assert so.friends_of("alice") == ["bob"] and so.friends_of("bob") == ["alice"]
    so.share_post("bob", 1, rec())
    assert len(so.feed(authors=so.friends_of("alice"))) == 1
    so.remove_friend("alice", "bob")
    assert so.friends_of("bob") == []
    # demande croisée → amis directement
    so.send_request("alice", "carl"); assert so.send_request("carl", "alice") == "friends"
    so.send_request("bob", "carl"); so.decline("carl", "bob")
    assert so.relation("carl", "bob") == "none"
    assert so.search_users("alice", "ca") == ["carl"]