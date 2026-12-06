"""Shared fixtures for the scheduler test suite.

Uses in-memory SQLite and test-only environment variables so importing the
application modules never touches real credentials, databases or networks.
"""

import os
import sys
from types import SimpleNamespace

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Test-only environment, set before any application module is imported.
# The encryption key is generated at runtime: never commit a literal key,
# even a throwaway one, since secret scanners flag anything in Fernet format.
from cryptography.fernet import Fernet  # noqa: E402

os.environ.setdefault("ENCRYPTION_KEY", Fernet.generate_key().decode())
os.environ.setdefault("SQLALCHEMY_DATABASE_URL", "sqlite:///:memory:")
os.environ.setdefault("RESEND_API_KEY", "test-key")
os.environ.setdefault("ZERODHA_ID", "test-zerodha")

from models import Base, User, UserStat  # noqa: E402


@pytest.fixture()
def db():
    engine = create_engine(
        "sqlite:///:memory:", connect_args={"check_same_thread": False}
    )
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    session = Session()
    yield session
    session.close()
    engine.dispose()


@pytest.fixture()
def user(db):
    user = User(public_id="test-public-id", email="test@example.com", name="Tester")
    db.add(user)
    db.commit()
    db.refresh(user)
    db.add(UserStat(user_id=user.id))
    db.commit()
    return user


@pytest.fixture()
def stats(db, user):
    return db.query(UserStat).filter(UserStat.user_id == user.id).first()


@pytest.fixture()
def mock_leetcode(monkeypatch):
    """Stub every network-touching helper used by check_dsa_completion.

    Returns knobs the tests mutate plus spies for the penalty and the
    streak recalculation. All helpers are imported lazily inside
    scheduler.check_dsa_completion, so patching the source modules covers
    every call site.
    """
    import helpers.leetcode as lc
    import helpers.problems as hp
    import scheduler

    state = SimpleNamespace(
        curated={},
        status_map={},
        daily={"slug": None, "id": None},
        solved=False,
        penalty_calls=[],
        streak_recalc_calls=[],
    )

    monkeypatch.setattr(
        hp, "get_curated_problems_for_user", lambda db, user, date_str: state.curated
    )
    monkeypatch.setattr(
        lc,
        "get_problems_status",
        lambda slugs, username=None, session=None: state.status_map,
    )
    monkeypatch.setattr(lc, "fetch_daily_problem", lambda: state.daily)
    monkeypatch.setattr(
        lc,
        "is_leetcode_solved_today",
        lambda username=None, session=None, daily_slug=None: state.solved,
    )
    monkeypatch.setattr(
        lc,
        "recalculate_user_streak",
        lambda user_id, db: state.streak_recalc_calls.append(user_id),
    )
    monkeypatch.setattr(
        scheduler,
        "execute_zerodha_penalty",
        lambda user, db: state.penalty_calls.append(user.id),
    )
    return state
