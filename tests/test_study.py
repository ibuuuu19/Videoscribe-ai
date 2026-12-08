import os, sys
from datetime import date, timedelta
import pytest


@pytest.fixture
def sl(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("DATABASE_URL", raising=False)
    import importlib
    from src import study_log
    importlib.reload(study_log)
    return study_log


def test_streak_and_week(sl):
    t = date.today()
    for i in range(3):
        sl.log_study("u", "analysis", "v", day=t - timedelta(days=i))
    assert sl.streak("u") == 3
    assert sl.streak("autre") == 0
    sl.log_study("u", "chat", "v", day=t - timedelta(days=5))
    assert sl.streak("u") == 3                       # trou : la série ne compte pas le jour -5
    assert 1 <= sl.week_count("u") <= 3 + 1


def test_streak_alive_until_end_of_day(sl):
    t = date.today()
    sl.log_study("u", "exam", "v", 3, 5, day=t - timedelta(days=1))
    sl.log_study("u", "exam", "v", 4, 5, day=t - timedelta(days=2))
    assert sl.streak("u") == 2


def test_scores_goal_invalid(sl):
    sl.log_study("u", "exam", "v", 4, 5)
    sl.log_study("u", "exam", "v", 5, 5)
    assert [p for _, p in sl.recent_scores("u")] == [80, 100]
    assert sl.log_study("u", "nimporte", "v") is False and sl.log_study("", "exam") is False
    assert sl.get_goal("u") == 5
    sl.set_goal("u", 99); assert sl.get_goal("u") == 7
    sl.set_goal("u", 0); assert sl.get_goal("u") == 1
    assert len(sl.daily_counts("u", 14)) == 14 and sl.daily_counts("u", 14)[-1][1] == 2