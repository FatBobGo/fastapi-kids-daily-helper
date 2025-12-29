"""Tests for database operations."""

import pytest
from datetime import datetime, timedelta
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from kids_daily_helper.database.models import Base, Activity, ActivityLog
from kids_daily_helper.database import crud


@pytest.fixture
def db_session():
    """Create a test database session."""
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    session = SessionLocal()

    yield session

    session.close()


@pytest.fixture
def sample_activities(db_session):
    """Create sample activities for testing."""
    activities = [
        crud.create_activity(db_session, "Reading", "📚", "Reading books"),
        crud.create_activity(db_session, "Dancing", "🕺", "Dance practice"),
        crud.create_activity(db_session, "Writing", "✍️", "Writing practice"),
    ]
    return activities


class TestActivityCRUD:
    """Test Activity CRUD operations."""

    def test_create_activity(self, db_session):
        """Test creating an activity."""
        activity = crud.create_activity(
            db_session, name="Reading", icon="📚", description="Reading books"
        )

        assert activity.id is not None
        assert activity.name == "Reading"
        assert activity.icon == "📚"
        assert activity.description == "Reading books"
        assert activity.created_at is not None

    def test_get_activity(self, db_session, sample_activities):
        """Test getting an activity by ID."""
        activity = crud.get_activity(db_session, sample_activities[0].id)

        assert activity is not None
        assert activity.name == "Reading"

    def test_get_activity_not_found(self, db_session):
        """Test getting a non-existent activity."""
        activity = crud.get_activity(db_session, 999)
        assert activity is None

    def test_get_activity_by_name(self, db_session, sample_activities):
        """Test getting an activity by name."""
        activity = crud.get_activity_by_name(db_session, "Reading")

        assert activity is not None
        assert activity.id == sample_activities[0].id

    def test_get_all_activities(self, db_session, sample_activities):
        """Test getting all activities."""
        activities = crud.get_all_activities(db_session)

        assert len(activities) == 3
        assert activities[0].name == "Dancing"  # Sorted by name


class TestActivityLogCRUD:
    """Test ActivityLog CRUD operations."""

    def test_create_activity_log(self, db_session, sample_activities):
        """Test creating an activity log."""
        log = crud.create_activity_log(
            db_session, activity_id=sample_activities[0].id, notes="Finished chapter 5"
        )

        assert log.id is not None
        assert log.activity_id == sample_activities[0].id
        assert log.notes == "Finished chapter 5"
        assert log.completed_at is not None

    def test_create_activity_log_with_custom_time(self, db_session, sample_activities):
        """Test creating an activity log with custom completion time."""
        custom_time = datetime(2024, 1, 15, 10, 30)
        log = crud.create_activity_log(
            db_session, activity_id=sample_activities[0].id, completed_at=custom_time
        )

        assert log.completed_at == custom_time

    def test_get_logs_for_date(self, db_session, sample_activities):
        """Test getting logs for a specific date."""
        # Create logs for today
        today = datetime.now()
        crud.create_activity_log(db_session, sample_activities[0].id)
        crud.create_activity_log(db_session, sample_activities[1].id)

        # Create log for yesterday
        yesterday = today - timedelta(days=1)
        crud.create_activity_log(
            db_session, sample_activities[2].id, completed_at=yesterday
        )

        # Get today's logs
        today_logs = crud.get_logs_for_date(db_session, today)
        assert len(today_logs) == 2

        # Get yesterday's logs
        yesterday_logs = crud.get_logs_for_date(db_session, yesterday)
        assert len(yesterday_logs) == 1

    def test_get_logs_for_date_range(self, db_session, sample_activities):
        """Test getting logs for a date range."""
        base_date = datetime(2024, 1, 15)

        # Create logs across multiple days
        for i in range(5):
            date = base_date + timedelta(days=i)
            crud.create_activity_log(
                db_session, sample_activities[0].id, completed_at=date
            )

        # Get logs for 3-day range
        start = base_date
        end = base_date + timedelta(days=3)
        logs = crud.get_logs_for_date_range(db_session, start, end)

        assert len(logs) == 3


class TestStatistics:
    """Test statistics operations."""

    def test_get_weekly_statistics(self, db_session, sample_activities):
        """Test getting weekly statistics."""
        # Create logs for the current week
        today = datetime.now()
        for i in range(7):
            date = today - timedelta(days=i)
            # Create 2 logs per day
            crud.create_activity_log(
                db_session, sample_activities[0].id, completed_at=date
            )
            crud.create_activity_log(
                db_session, sample_activities[1].id, completed_at=date
            )

        stats = crud.get_weekly_statistics(db_session)

        assert stats["period"] == "weekly"
        assert stats["total_count"] == 14
        assert len(stats["daily_counts"]) == 7
        assert len(stats["activity_counts"]) == 2

    def test_get_monthly_statistics(self, db_session, sample_activities):
        """Test getting monthly statistics."""
        # Create logs for the current month
        today = datetime.now()
        start_of_month = today.replace(day=1)

        for i in range(10):
            date = start_of_month + timedelta(days=i)
            crud.create_activity_log(
                db_session, sample_activities[0].id, completed_at=date
            )

        stats = crud.get_monthly_statistics(db_session)

        assert stats["period"] == "monthly"
        assert stats["total_count"] == 10
        assert "Reading" in stats["activity_counts"]

    def test_get_current_streak_zero(self, db_session, sample_activities):
        """Test streak calculation when no activities today."""
        # Create log for yesterday
        yesterday = datetime.now() - timedelta(days=1)
        crud.create_activity_log(
            db_session, sample_activities[0].id, completed_at=yesterday
        )

        streak = crud.get_current_streak(db_session)
        assert streak == 0

    def test_get_current_streak_consecutive(self, db_session, sample_activities):
        """Test streak calculation for consecutive days."""
        today = datetime.now()

        # Create logs for 5 consecutive days (including today)
        for i in range(5):
            date = today - timedelta(days=i)
            crud.create_activity_log(
                db_session, sample_activities[0].id, completed_at=date
            )

        streak = crud.get_current_streak(db_session)
        assert streak == 5

    def test_get_current_streak_broken(self, db_session, sample_activities):
        """Test streak calculation with broken streak."""
        today = datetime.now()

        # Create logs for today and yesterday
        crud.create_activity_log(
            db_session, sample_activities[0].id, completed_at=today
        )
        crud.create_activity_log(
            db_session, sample_activities[0].id, completed_at=today - timedelta(days=1)
        )

        # Skip day before yesterday
        # Create log 3 days ago
        crud.create_activity_log(
            db_session, sample_activities[0].id, completed_at=today - timedelta(days=3)
        )

        streak = crud.get_current_streak(db_session)
        assert streak == 2  # Only today and yesterday count
