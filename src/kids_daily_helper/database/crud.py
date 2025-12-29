"""CRUD operations for database models."""

from datetime import datetime, timedelta
from typing import Optional

from sqlalchemy import func, and_, extract
from sqlalchemy.orm import Session

from kids_daily_helper.database.models import Activity, ActivityLog
from kids_daily_helper.logger import logger


# Activity CRUD operations


def create_activity(
    db: Session, name: str, icon: str, description: Optional[str] = None
) -> Activity:
    """
    Create a new activity.

    Args:
        db: Database session
        name: Activity name
        icon: Activity icon (emoji)
        description: Optional activity description

    Returns:
        Created activity
    """
    logger.info(f"Creating activity: {name}")
    activity = Activity(name=name, icon=icon, description=description)
    db.add(activity)
    db.commit()
    db.refresh(activity)
    logger.info(f"Activity created: {activity}")
    return activity


def get_activity(db: Session, activity_id: int) -> Optional[Activity]:
    """
    Get activity by ID.

    Args:
        db: Database session
        activity_id: Activity ID

    Returns:
        Activity or None if not found
    """
    return db.query(Activity).filter(Activity.id == activity_id).first()


def get_activity_by_name(db: Session, name: str) -> Optional[Activity]:
    """
    Get activity by name.

    Args:
        db: Database session
        name: Activity name

    Returns:
        Activity or None if not found
    """
    return db.query(Activity).filter(Activity.name == name).first()


def get_all_activities(db: Session) -> list[Activity]:
    """
    Get all activities.

    Args:
        db: Database session

    Returns:
        List of all activities
    """
    return db.query(Activity).order_by(Activity.name).all()


# Activity Log CRUD operations


def create_activity_log(
    db: Session,
    activity_id: int,
    notes: Optional[str] = None,
    completed_at: Optional[datetime] = None,
) -> ActivityLog:
    """
    Create a new activity log entry.

    Args:
        db: Database session
        activity_id: Activity ID
        notes: Optional notes
        completed_at: Optional completion time (defaults to now)

    Returns:
        Created activity log
    """
    logger.info(f"Creating activity log for activity_id: {activity_id}")
    log = ActivityLog(
        activity_id=activity_id,
        notes=notes,
        completed_at=completed_at or datetime.now(),
    )
    db.add(log)
    db.commit()
    db.refresh(log)
    logger.info(f"Activity log created: {log}")
    return log


def get_logs_for_date(db: Session, date: datetime) -> list[ActivityLog]:
    """
    Get all activity logs for a specific date.

    Args:
        db: Database session
        date: Date to query

    Returns:
        List of activity logs for the date
    """
    start_of_day = date.replace(hour=0, minute=0, second=0, microsecond=0)
    end_of_day = start_of_day + timedelta(days=1)

    return (
        db.query(ActivityLog)
        .filter(
            and_(
                ActivityLog.completed_at >= start_of_day,
                ActivityLog.completed_at < end_of_day,
            )
        )
        .order_by(ActivityLog.completed_at)
        .all()
    )


def get_logs_for_date_range(
    db: Session, start_date: datetime, end_date: datetime
) -> list[ActivityLog]:
    """
    Get all activity logs for a date range.

    Args:
        db: Database session
        start_date: Start date (inclusive)
        end_date: End date (exclusive)

    Returns:
        List of activity logs in the date range
    """
    return (
        db.query(ActivityLog)
        .filter(
            and_(
                ActivityLog.completed_at >= start_date,
                ActivityLog.completed_at < end_date,
            )
        )
        .order_by(ActivityLog.completed_at)
        .all()
    )


# Statistics operations


def get_weekly_statistics(db: Session, date: Optional[datetime] = None) -> dict:
    """
    Get weekly statistics for activities.

    Args:
        db: Database session
        date: Reference date (defaults to today)

    Returns:
        Dictionary with daily counts and activity breakdown
    """
    if date is None:
        date = datetime.now()

    # Calculate start of week (Monday)
    start_of_week = date - timedelta(days=date.weekday())
    start_of_week = start_of_week.replace(hour=0, minute=0, second=0, microsecond=0)
    end_of_week = start_of_week + timedelta(days=7)

    logger.info(f"Getting weekly statistics from {start_of_week} to {end_of_week}")

    # Get all logs for the week
    logs = get_logs_for_date_range(db, start_of_week, end_of_week)

    # Count by day
    daily_counts = {}
    for i in range(7):
        day = start_of_week + timedelta(days=i)
        daily_counts[day.strftime("%Y-%m-%d")] = 0

    # Count by activity
    activity_counts = {}

    for log in logs:
        day_key = log.completed_at.strftime("%Y-%m-%d")
        daily_counts[day_key] += 1

        activity_name = log.activity.name
        activity_counts[activity_name] = activity_counts.get(activity_name, 0) + 1

    return {
        "period": "weekly",
        "start_date": start_of_week.isoformat(),
        "end_date": end_of_week.isoformat(),
        "daily_counts": daily_counts,
        "activity_counts": activity_counts,
        "total_count": len(logs),
    }


def get_monthly_statistics(db: Session, date: Optional[datetime] = None) -> dict:
    """
    Get monthly statistics for activities.

    Args:
        db: Database session
        date: Reference date (defaults to today)

    Returns:
        Dictionary with daily counts and activity breakdown
    """
    if date is None:
        date = datetime.now()

    # Calculate start of month
    start_of_month = date.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

    # Calculate end of month (start of next month)
    if start_of_month.month == 12:
        end_of_month = start_of_month.replace(year=start_of_month.year + 1, month=1)
    else:
        end_of_month = start_of_month.replace(month=start_of_month.month + 1)

    logger.info(f"Getting monthly statistics from {start_of_month} to {end_of_month}")

    # Get all logs for the month
    logs = get_logs_for_date_range(db, start_of_month, end_of_month)

    # Count by day
    daily_counts = {}
    current_day = start_of_month
    while current_day < end_of_month:
        daily_counts[current_day.strftime("%Y-%m-%d")] = 0
        current_day += timedelta(days=1)

    # Count by activity
    activity_counts = {}

    for log in logs:
        day_key = log.completed_at.strftime("%Y-%m-%d")
        daily_counts[day_key] += 1

        activity_name = log.activity.name
        activity_counts[activity_name] = activity_counts.get(activity_name, 0) + 1

    return {
        "period": "monthly",
        "start_date": start_of_month.isoformat(),
        "end_date": end_of_month.isoformat(),
        "daily_counts": daily_counts,
        "activity_counts": activity_counts,
        "total_count": len(logs),
    }


def get_current_streak(db: Session) -> int:
    """
    Calculate the current streak of consecutive days with completed activities.

    Args:
        db: Database session

    Returns:
        Current streak count in days
    """
    today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    streak = 0
    current_date = today

    while True:
        logs = get_logs_for_date(db, current_date)
        if logs:
            streak += 1
            current_date -= timedelta(days=1)
        else:
            # If today has no logs, streak is 0
            # If checking previous days and no logs found, break
            if current_date == today:
                streak = 0
            break

    logger.info(f"Current streak: {streak} days")
    return streak
