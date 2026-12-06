"""Tests for the reward/penalty core of scheduler.check_dsa_completion."""

from datetime import datetime, timedelta

import pytest

from models import QuestionCompletion, UserInventory
from scheduler import check_dsa_completion

TODAY = datetime.now().date()
YESTERDAY = TODAY - timedelta(days=1)


def _curated(difficulty, qid=1, slug="two-sum"):
    return {difficulty.lower(): {"slug": slug, "difficulty": difficulty, "id": qid}}


# --- Curated problem rewards -------------------------------------------------


def test_easy_problem_grants_coins_and_xp(db, user, stats, mock_leetcode):
    stats.last_activity_date = TODAY
    db.commit()
    mock_leetcode.curated = _curated("Easy")
    mock_leetcode.status_map = {"two-sum": "completed"}
    mock_leetcode.solved = True

    check_dsa_completion(user, db)

    db.refresh(stats)
    assert stats.gamcoins == 10
    assert stats.total_xp == 50
    assert (
        db.query(QuestionCompletion)
        .filter(QuestionCompletion.user_id == user.id, QuestionCompletion.question_id == 1)
        .count()
        == 1
    )


@pytest.mark.parametrize(
    "difficulty,coins,xp", [("Medium", 25, 100), ("Hard", 50, 200)]
)
def test_medium_and_hard_reward_amounts(
    difficulty, coins, xp, db, user, stats, mock_leetcode
):
    stats.last_activity_date = TODAY
    db.commit()
    mock_leetcode.curated = _curated(difficulty)
    mock_leetcode.status_map = {"two-sum": "completed"}
    mock_leetcode.solved = True

    check_dsa_completion(user, db)

    db.refresh(stats)
    assert stats.gamcoins == coins
    assert stats.total_xp == xp


def test_completed_problem_is_never_rewarded_twice(db, user, stats, mock_leetcode):
    stats.last_activity_date = TODAY
    db.add(QuestionCompletion(user_id=user.id, question_id=1))
    db.commit()
    mock_leetcode.curated = _curated("Easy")
    mock_leetcode.status_map = {"two-sum": "completed"}
    mock_leetcode.solved = True

    check_dsa_completion(user, db)

    db.refresh(stats)
    assert stats.gamcoins == 0
    assert stats.total_xp == 0


def test_unknown_difficulty_grants_nothing(db, user, stats, mock_leetcode):
    stats.last_activity_date = TODAY
    db.commit()
    mock_leetcode.curated = _curated("Nightmare")
    mock_leetcode.status_map = {"two-sum": "completed"}
    mock_leetcode.solved = True

    check_dsa_completion(user, db)

    db.refresh(stats)
    assert stats.gamcoins == 0
    assert db.query(QuestionCompletion).count() == 0


def test_unsolved_curated_problem_grants_nothing(db, user, stats, mock_leetcode):
    stats.last_activity_date = TODAY
    db.commit()
    mock_leetcode.curated = _curated("Easy")
    mock_leetcode.status_map = {"two-sum": "attempted"}
    mock_leetcode.solved = True

    check_dsa_completion(user, db)

    db.refresh(stats)
    assert stats.gamcoins == 0
    assert db.query(QuestionCompletion).count() == 0


# --- Daily problem bonus ------------------------------------------------------


def test_daily_problem_bonus_granted_once(db, user, stats, mock_leetcode):
    stats.last_activity_date = TODAY
    db.commit()
    mock_leetcode.daily = {"slug": "daily-q", "id": 999}
    mock_leetcode.solved = True

    check_dsa_completion(user, db)

    db.refresh(stats)
    assert stats.gamcoins == 30
    assert stats.total_xp == 150
    assert (
        db.query(QuestionCompletion)
        .filter(QuestionCompletion.question_id == 999)
        .count()
        == 1
    )


# --- Streak and life refills --------------------------------------------------


def test_solved_day_updates_streak_counters(db, user, stats, mock_leetcode):
    stats.last_activity_date = YESTERDAY
    db.commit()
    mock_leetcode.solved = True

    check_dsa_completion(user, db)

    db.refresh(stats)
    assert mock_leetcode.streak_recalc_calls == [user.id]
    assert stats.problems_solved == 1
    assert stats.problems_since_last_life == 1
    assert stats.last_activity_date == TODAY


def test_life_refill_after_seven_problems(db, user, stats, mock_leetcode):
    stats.last_activity_date = YESTERDAY
    stats.problems_since_last_life = 6
    stats.lives = 2
    db.commit()
    mock_leetcode.solved = True

    check_dsa_completion(user, db)

    db.refresh(stats)
    assert stats.lives == 3
    assert stats.problems_since_last_life == 0


def test_life_refill_capped_at_max(db, user, stats, mock_leetcode):
    stats.last_activity_date = YESTERDAY
    stats.problems_since_last_life = 6
    stats.lives = 5  # normal mode max
    db.commit()
    mock_leetcode.solved = True

    check_dsa_completion(user, db)

    db.refresh(stats)
    assert stats.lives == 5
    assert stats.problems_since_last_life == 0


# --- Penalties ----------------------------------------------------------------


def test_normal_mode_consumes_a_life_before_penalty(db, user, stats, mock_leetcode):
    stats.current_streak = 5
    stats.lives = 3
    db.commit()
    mock_leetcode.solved = False

    check_dsa_completion(user, db)

    db.refresh(stats)
    assert stats.lives == 2
    assert stats.current_streak == 5
    assert mock_leetcode.penalty_calls == []


def test_normal_mode_penalty_when_last_life_is_spent(db, user, stats, mock_leetcode):
    stats.current_streak = 5
    stats.lives = 1
    db.commit()
    mock_leetcode.solved = False

    check_dsa_completion(user, db)


from datetime import datetime, timedelta

import pytest

from models import QuestionCompletion, UserInventory
from scheduler import check_dsa_completion

TODAY = datetime.now().date()
YESTERDAY = TODAY - timedelta(days=1)


def _curated(difficulty, qid=1, slug="two-sum"):
    return {difficulty.lower(): {"slug": slug, "difficulty": difficulty, "id": qid}}


# --- Curated problem rewards -------------------------------------------------


def test_easy_problem_grants_coins_and_xp(db, user, stats, mock_leetcode):
    stats.last_activity_date = TODAY
    db.commit()
    mock_leetcode.curated = _curated("Easy")
    mock_leetcode.status_map = {"two-sum": "completed"}
    mock_leetcode.solved = True

    check_dsa_completion(user, db)

    db.refresh(stats)
    assert stats.gamcoins == 10
    assert stats.total_xp == 50
    assert (
        db.query(QuestionCompletion)
        .filter(QuestionCompletion.user_id == user.id, QuestionCompletion.question_id == 1)
        .count()
        == 1
    )


@pytest.mark.parametrize(
    "difficulty,coins,xp", [("Medium", 25, 100), ("Hard", 50, 200)]
)
def test_medium_and_hard_reward_amounts(
    difficulty, coins, xp, db, user, stats, mock_leetcode
):
    stats.last_activity_date = TODAY
    db.commit()
    mock_leetcode.curated = _curated(difficulty)
    mock_leetcode.status_map = {"two-sum": "completed"}
    mock_leetcode.solved = True

    check_dsa_completion(user, db)

    db.refresh(stats)
    assert stats.gamcoins == coins
    assert stats.total_xp == xp


def test_completed_problem_is_never_rewarded_twice(db, user, stats, mock_leetcode):
    stats.last_activity_date = TODAY
    db.add(QuestionCompletion(user_id=user.id, question_id=1))
    db.commit()
    mock_leetcode.curated = _curated("Easy")
    mock_leetcode.status_map = {"two-sum": "completed"}
    mock_leetcode.solved = True

    check_dsa_completion(user, db)

    db.refresh(stats)
    assert stats.gamcoins == 0
    assert stats.total_xp == 0


def test_unknown_difficulty_grants_nothing(db, user, stats, mock_leetcode):
    stats.last_activity_date = TODAY
    db.commit()
    mock_leetcode.curated = _curated("Nightmare")
    mock_leetcode.status_map = {"two-sum": "completed"}
    mock_leetcode.solved = True

    check_dsa_completion(user, db)

    db.refresh(stats)
    assert stats.gamcoins == 0
    assert db.query(QuestionCompletion).count() == 0


def test_unsolved_curated_problem_grants_nothing(db, user, stats, mock_leetcode):
    stats.last_activity_date = TODAY
    db.commit()
    mock_leetcode.curated = _curated("Easy")
    mock_leetcode.status_map = {"two-sum": "attempted"}
    mock_leetcode.solved = True

    check_dsa_completion(user, db)

    db.refresh(stats)
    assert stats.gamcoins == 0
    assert db.query(QuestionCompletion).count() == 0


# --- Daily problem bonus ------------------------------------------------------


def test_daily_problem_bonus_granted_once(db, user, stats, mock_leetcode):
    stats.last_activity_date = TODAY
    db.commit()
    mock_leetcode.daily = {"slug": "daily-q", "id": 999}
    mock_leetcode.solved = True

    check_dsa_completion(user, db)

    db.refresh(stats)
    assert stats.gamcoins == 30
    assert stats.total_xp == 150
    assert (
        db.query(QuestionCompletion)
        .filter(QuestionCompletion.question_id == 999)
        .count()
        == 1
    )


# --- Streak and life refills --------------------------------------------------


def test_solved_day_updates_streak_counters(db, user, stats, mock_leetcode):
    stats.last_activity_date = YESTERDAY
    db.commit()
    mock_leetcode.solved = True

    check_dsa_completion(user, db)

    db.refresh(stats)
    assert mock_leetcode.streak_recalc_calls == [user.id]
    assert stats.problems_solved == 1
    assert stats.problems_since_last_life == 1
    assert stats.last_activity_date == TODAY


def test_life_refill_after_seven_problems(db, user, stats, mock_leetcode):
    stats.last_activity_date = YESTERDAY
    stats.problems_since_last_life = 6
    stats.lives = 2
    db.commit()
    mock_leetcode.solved = True

    check_dsa_completion(user, db)

    db.refresh(stats)
    assert stats.lives == 3
    assert stats.problems_since_last_life == 0


def test_life_refill_capped_at_max(db, user, stats, mock_leetcode):
    stats.last_activity_date = YESTERDAY
    stats.problems_since_last_life = 6
    stats.lives = 5  # normal mode max
    db.commit()
    mock_leetcode.solved = True

    check_dsa_completion(user, db)

    db.refresh(stats)
    assert stats.lives == 5
    assert stats.problems_since_last_life == 0


# --- Penalties ----------------------------------------------------------------


def test_normal_mode_consumes_a_life_before_penalty(db, user, stats, mock_leetcode):
    stats.current_streak = 5
    stats.lives = 3
    db.commit()
    mock_leetcode.solved = False

    check_dsa_completion(user, db)

    db.refresh(stats)
    assert stats.lives == 2
    assert stats.current_streak == 5
    assert mock_leetcode.penalty_calls == []


def test_normal_mode_penalty_when_last_life_is_spent(db, user, stats, mock_leetcode):
    stats.current_streak = 5
    stats.lives = 1
    db.commit()
    mock_leetcode.solved = False

    check_dsa_completion(user, db)

    db.refresh(stats)
    assert stats.lives == 0
    assert stats.current_streak == 0
    assert mock_leetcode.penalty_calls == [user.id]


def test_hardcore_mode_penalizes_immediately(db, user, stats, mock_leetcode):
    stats.difficulty_mode = "hardcore"
    stats.current_streak = 5
    stats.lives = 3
    db.commit()
    mock_leetcode.solved = False

    check_dsa_completion(user, db)

    db.refresh(stats)
    assert stats.lives == 3  # lives are not consumed in hardcore
    assert stats.current_streak == 0
    assert mock_leetcode.penalty_calls == [user.id]


def test_sandbox_mode_never_penalizes(db, user, stats, mock_leetcode):
    stats.difficulty_mode = "sandbox"
    stats.current_streak = 5
    stats.lives = 0
    db.commit()
    mock_leetcode.solved = False

    check_dsa_completion(user, db)

    db.refresh(stats)
    assert stats.current_streak == 5
    assert mock_leetcode.penalty_calls == []


def test_streak_freeze_is_consumed_instead_of_penalty(db, user, stats, mock_leetcode):
    stats.current_streak = 7
    stats.lives = 0
    db.add(
        UserInventory(user_id=user.id, item_id="streak-freeze", quantity=1)
    )
    db.commit()
    mock_leetcode.solved = False

    check_dsa_completion(user, db)

    db.refresh(stats)
    freeze = db.query(UserInventory).filter(UserInventory.user_id == user.id).first()
    assert freeze.quantity == 0
    assert stats.current_streak == 7
    assert mock_leetcode.penalty_calls == []
