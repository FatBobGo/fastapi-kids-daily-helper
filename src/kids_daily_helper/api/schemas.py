"""Pydantic schemas for request/response validation."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict


# Activity schemas


class ActivityBase(BaseModel):
    """Base activity schema."""

    name: str = Field(..., min_length=1, max_length=100, description="Activity name")
    icon: str = Field(
        ..., min_length=1, max_length=10, description="Activity icon (emoji)"
    )
    description: Optional[str] = Field(
        None, max_length=500, description="Activity description"
    )


class ActivityCreate(ActivityBase):
    """Schema for creating an activity."""

    pass


class ActivityResponse(ActivityBase):
    """Schema for activity response."""

    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# Activity Log schemas


class ActivityLogBase(BaseModel):
    """Base activity log schema."""

    activity_id: int = Field(..., gt=0, description="Activity ID")
    notes: Optional[str] = Field(None, max_length=500, description="Optional notes")


class ActivityLogCreate(ActivityLogBase):
    """Schema for creating an activity log."""

    completed_at: Optional[datetime] = Field(
        None, description="Completion time (defaults to now)"
    )


class ActivityLogResponse(ActivityLogBase):
    """Schema for activity log response."""

    id: int
    completed_at: datetime
    activity: ActivityResponse

    model_config = ConfigDict(from_attributes=True)


# Statistics schemas


class DailyCount(BaseModel):
    """Schema for daily activity count."""

    date: str = Field(..., description="Date in YYYY-MM-DD format")
    count: int = Field(..., ge=0, description="Number of activities completed")


class ActivityCount(BaseModel):
    """Schema for activity count."""

    activity_name: str
    count: int = Field(..., ge=0)


class StatisticsResponse(BaseModel):
    """Schema for statistics response."""

    period: str = Field(..., description="Period type (weekly/monthly)")
    start_date: str = Field(..., description="Start date ISO format")
    end_date: str = Field(..., description="End date ISO format")
    daily_counts: dict[str, int] = Field(..., description="Daily activity counts")
    activity_counts: dict[str, int] = Field(..., description="Activity breakdown")
    total_count: int = Field(..., ge=0, description="Total activities completed")


class StreakResponse(BaseModel):
    """Schema for streak response."""

    current_streak: int = Field(..., ge=0, description="Current streak in days")
    message: str = Field(..., description="Encouraging message")


# Error schemas


class ErrorResponse(BaseModel):
    """Schema for error responses."""

    detail: str = Field(..., description="Error message")
