"""Tests for API endpoints."""

import pytest
from datetime import datetime
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from kids_daily_helper.main import app
from kids_daily_helper.database.models import Base
from kids_daily_helper.database import get_db, crud


# Test database setup
@pytest.fixture(scope="function")
def test_engine():
    """Create a test database engine."""
    engine = create_engine(
        "sqlite:///:memory:", connect_args={"check_same_thread": False}
    )
    Base.metadata.create_all(engine)
    yield engine
    Base.metadata.drop_all(engine)


@pytest.fixture(scope="function")
def db_session(test_engine):
    """Create a test database session."""
    SessionLocal = sessionmaker(bind=test_engine, autocommit=False, autoflush=False)
    session = SessionLocal()

    yield session

    session.rollback()
    session.close()


@pytest.fixture(scope="function")
def client(test_engine, db_session):
    """Create a test client with test database."""

    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


@pytest.fixture
def sample_activities(db_session):
    """Create sample activities."""
    activities = [
        crud.create_activity(db_session, "Reading", "📚", "Reading books"),
        crud.create_activity(db_session, "Dancing", "🕺", "Dance practice"),
    ]
    return activities


class TestActivityEndpoints:
    """Test activity endpoints."""

    def test_get_activities_empty(self, client):
        """Test getting activities when none exist."""
        response = client.get("/api/activities")
        assert response.status_code == 200
        assert response.json() == []

    def test_get_activities(self, client, sample_activities):
        """Test getting all activities."""
        response = client.get("/api/activities")
        assert response.status_code == 200

        data = response.json()
        assert len(data) == 2
        assert data[0]["name"] == "Dancing"  # Sorted by name

    def test_create_activity(self, client):
        """Test creating a new activity."""
        activity_data = {
            "name": "Math Practice",
            "icon": "🧮",
            "description": "Mathematics exercises",
        }

        response = client.post("/api/activities", json=activity_data)
        assert response.status_code == 201

        data = response.json()
        assert data["name"] == "Math Practice"
        assert data["icon"] == "🧮"
        assert data["id"] is not None

    def test_create_duplicate_activity(self, client, sample_activities):
        """Test creating a duplicate activity."""
        activity_data = {
            "name": "Reading",
            "icon": "📚",
            "description": "Reading books",
        }

        response = client.post("/api/activities", json=activity_data)
        assert response.status_code == 400
        assert "already exists" in response.json()["detail"]

    def test_get_activity_by_id(self, client, sample_activities):
        """Test getting a specific activity."""
        activity_id = sample_activities[0].id
        response = client.get(f"/api/activities/{activity_id}")

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == activity_id
        assert data["name"] == "Reading"

    def test_get_activity_not_found(self, client):
        """Test getting a non-existent activity."""
        response = client.get("/api/activities/999")
        assert response.status_code == 404


class TestActivityLogEndpoints:
    """Test activity log endpoints."""

    def test_create_log(self, client, sample_activities):
        """Test creating an activity log."""
        log_data = {
            "activity_id": sample_activities[0].id,
            "notes": "Finished chapter 5",
        }

        response = client.post("/api/logs", json=log_data)
        assert response.status_code == 201

        data = response.json()
        assert data["activity_id"] == sample_activities[0].id
        assert data["notes"] == "Finished chapter 5"
        assert data["activity"]["name"] == "Reading"

    def test_create_log_invalid_activity(self, client):
        """Test creating a log with invalid activity ID."""
        log_data = {"activity_id": 999}

        response = client.post("/api/logs", json=log_data)
        assert response.status_code == 404

    def test_get_today_logs(self, client, sample_activities, db_session):
        """Test getting today's logs."""
        # Create some logs
        crud.create_activity_log(db_session, sample_activities[0].id)
        crud.create_activity_log(db_session, sample_activities[1].id)

        response = client.get("/api/logs/today")
        assert response.status_code == 200

        data = response.json()
        assert len(data) == 2

    def test_get_logs_by_date(self, client, sample_activities, db_session):
        """Test getting logs for a specific date."""
        # Create a log with specific date
        specific_date = datetime(2024, 1, 15, 10, 0)
        crud.create_activity_log(
            db_session, sample_activities[0].id, completed_at=specific_date
        )

        response = client.get("/api/logs/date/2024-01-15")
        assert response.status_code == 200

        data = response.json()
        assert len(data) == 1

    def test_get_logs_invalid_date(self, client):
        """Test getting logs with invalid date format."""
        response = client.get("/api/logs/date/invalid-date")
        assert response.status_code == 400


class TestStatisticsEndpoints:
    """Test statistics endpoints."""

    def test_get_weekly_stats(self, client, sample_activities, db_session):
        """Test getting weekly statistics."""
        # Create some logs
        crud.create_activity_log(db_session, sample_activities[0].id)
        crud.create_activity_log(db_session, sample_activities[1].id)

        response = client.get("/api/statistics/weekly")
        assert response.status_code == 200

        data = response.json()
        assert data["period"] == "weekly"
        assert data["total_count"] == 2
        assert "daily_counts" in data
        assert "activity_counts" in data

    def test_get_monthly_stats(self, client, sample_activities, db_session):
        """Test getting monthly statistics."""
        # Create some logs
        crud.create_activity_log(db_session, sample_activities[0].id)

        response = client.get("/api/statistics/monthly")
        assert response.status_code == 200

        data = response.json()
        assert data["period"] == "monthly"
        assert data["total_count"] == 1

    def test_get_streak_zero(self, client):
        """Test getting streak when no activities."""
        response = client.get("/api/statistics/streak")
        assert response.status_code == 200

        data = response.json()
        assert data["current_streak"] == 0
        assert "Start your streak" in data["message"]

    def test_get_streak_with_activities(self, client, sample_activities, db_session):
        """Test getting streak with activities."""
        # Create activity for today
        crud.create_activity_log(db_session, sample_activities[0].id)

        response = client.get("/api/statistics/streak")
        assert response.status_code == 200

        data = response.json()
        assert data["current_streak"] == 1
        assert "Great start" in data["message"]


class TestHealthEndpoint:
    """Test health check endpoint."""

    def test_health_check(self, client):
        """Test health check endpoint."""
        response = client.get("/api/health")
        assert response.status_code == 200

        data = response.json()
        assert data["status"] == "healthy"
        assert "timestamp" in data
