"""API routes for Kids Daily Helper application."""

from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from kids_daily_helper.database import get_db
from kids_daily_helper.database import crud
from kids_daily_helper.api.schemas import (
    ActivityCreate,
    ActivityResponse,
    ActivityLogCreate,
    ActivityLogResponse,
    StatisticsResponse,
    StreakResponse,
    ErrorResponse,
)
from kids_daily_helper.logger import logger


router = APIRouter(prefix="/api", tags=["api"])


# Activity endpoints


@router.get(
    "/activities",
    response_model=list[ActivityResponse],
    summary="Get all activities",
    description="Retrieve a list of all available activities",
)
def get_activities(db: Session = Depends(get_db)):
    """Get all activities."""
    logger.info("GET /api/activities")
    activities = crud.get_all_activities(db)
    return activities


@router.post(
    "/activities",
    response_model=ActivityResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new activity",
    description="Create a new activity type",
    responses={400: {"model": ErrorResponse}},
)
def create_activity(activity: ActivityCreate, db: Session = Depends(get_db)):
    """Create a new activity."""
    logger.info(f"POST /api/activities - {activity.name}")

    # Check if activity already exists
    existing = crud.get_activity_by_name(db, activity.name)
    if existing:
        logger.warning(f"Activity already exists: {activity.name}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Activity '{activity.name}' already exists",
        )

    new_activity = crud.create_activity(
        db, name=activity.name, icon=activity.icon, description=activity.description
    )
    return new_activity


@router.get(
    "/activities/{activity_id}",
    response_model=ActivityResponse,
    summary="Get activity by ID",
    description="Retrieve a specific activity by its ID",
    responses={404: {"model": ErrorResponse}},
)
def get_activity(activity_id: int, db: Session = Depends(get_db)):
    """Get activity by ID."""
    logger.info(f"GET /api/activities/{activity_id}")
    activity = crud.get_activity(db, activity_id)
    if not activity:
        logger.warning(f"Activity not found: {activity_id}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Activity with ID {activity_id} not found",
        )
    return activity


# Activity Log endpoints


@router.post(
    "/logs",
    response_model=ActivityLogResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Log an activity completion",
    description="Create a log entry for a completed activity",
    responses={404: {"model": ErrorResponse}},
)
def create_log(log: ActivityLogCreate, db: Session = Depends(get_db)):
    """Create an activity log entry."""
    logger.info(f"POST /api/logs - activity_id: {log.activity_id}")

    # Verify activity exists
    activity = crud.get_activity(db, log.activity_id)
    if not activity:
        logger.warning(f"Activity not found: {log.activity_id}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Activity with ID {log.activity_id} not found",
        )

    new_log = crud.create_activity_log(
        db, activity_id=log.activity_id, notes=log.notes, completed_at=log.completed_at
    )
    return new_log


@router.get(
    "/logs/today",
    response_model=list[ActivityLogResponse],
    summary="Get today's activity logs",
    description="Retrieve all activity logs completed today",
)
def get_today_logs(db: Session = Depends(get_db)):
    """Get today's activity logs."""
    logger.info("GET /api/logs/today")
    today = datetime.now()
    logs = crud.get_logs_for_date(db, today)
    return logs


@router.get(
    "/logs/date/{date}",
    response_model=list[ActivityLogResponse],
    summary="Get activity logs for a specific date",
    description="Retrieve all activity logs for a specific date (YYYY-MM-DD)",
)
def get_logs_by_date(date: str, db: Session = Depends(get_db)):
    """Get activity logs for a specific date."""
    logger.info(f"GET /api/logs/date/{date}")
    try:
        date_obj = datetime.strptime(date, "%Y-%m-%d")
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid date format. Use YYYY-MM-DD",
        )

    logs = crud.get_logs_for_date(db, date_obj)
    return logs


# Statistics endpoints


@router.get(
    "/statistics/weekly",
    response_model=StatisticsResponse,
    summary="Get weekly statistics",
    description="Retrieve activity statistics for the current week",
)
def get_weekly_stats(db: Session = Depends(get_db)):
    """Get weekly statistics."""
    logger.info("GET /api/statistics/weekly")
    stats = crud.get_weekly_statistics(db)
    return stats


@router.get(
    "/statistics/monthly",
    response_model=StatisticsResponse,
    summary="Get monthly statistics",
    description="Retrieve activity statistics for the current month",
)
def get_monthly_stats(db: Session = Depends(get_db)):
    """Get monthly statistics."""
    logger.info("GET /api/statistics/monthly")
    stats = crud.get_monthly_statistics(db)
    return stats


@router.get(
    "/statistics/streak",
    response_model=StreakResponse,
    summary="Get current streak",
    description="Get the current streak of consecutive days with completed activities",
)
def get_streak(db: Session = Depends(get_db)):
    """Get current streak."""
    logger.info("GET /api/statistics/streak")
    streak = crud.get_current_streak(db)

    # Generate encouraging message
    if streak == 0:
        message = "Start your streak today! 🌟"
    elif streak == 1:
        message = "Great start! Keep it up! 🎉"
    elif streak < 7:
        message = f"Amazing! {streak} days in a row! 🔥"
    elif streak < 30:
        message = f"Incredible! {streak} days streak! You're on fire! 🚀"
    else:
        message = f"Legendary! {streak} days streak! You're unstoppable! 👑"

    return {"current_streak": streak, "message": message}


# Health check endpoint


@router.get(
    "/health", summary="Health check", description="Check if the API is running"
)
def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}
