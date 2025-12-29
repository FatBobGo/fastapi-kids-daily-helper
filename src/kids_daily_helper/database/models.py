"""Database models for Kids Daily Helper application."""

from datetime import datetime
from typing import Optional

from sqlalchemy import String, DateTime, Integer, ForeignKey, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    """Base class for all database models."""

    pass


class Activity(Base):
    """Activity model representing different types of daily activities."""

    __tablename__ = "activities"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(
        String(100), unique=True, nullable=False, index=True
    )
    icon: Mapped[str] = mapped_column(String(10), nullable=False)  # Emoji icon
    description: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )

    # Relationship
    logs: Mapped[list["ActivityLog"]] = relationship(
        "ActivityLog", back_populates="activity", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Activity(id={self.id}, name='{self.name}', icon='{self.icon}')>"


class ActivityLog(Base):
    """Activity log model for tracking completed activities."""

    __tablename__ = "activity_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    activity_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("activities.id"), nullable=False, index=True
    )
    completed_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False, index=True
    )
    notes: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

    # Relationship
    activity: Mapped["Activity"] = relationship("Activity", back_populates="logs")

    def __repr__(self) -> str:
        return f"<ActivityLog(id={self.id}, activity_id={self.activity_id}, completed_at={self.completed_at})>"
