"""SQLAlchemy ORM models for Sentinel."""

from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    Boolean,
    DateTime,
    Text,
    Index,
)

from app.database import Base


class User(Base):
    """Application user for authentication."""

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(150), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    created_at = Column(
        DateTime, nullable=False, default=lambda: datetime.now(timezone.utc)
    )

    def __repr__(self) -> str:
        return f"<User id={self.id} username={self.username!r}>"


class LogEntry(Base):
    """A single log entry ingested into the system."""

    __tablename__ = "log_entries"
    __table_args__ = (
        Index("ix_log_source_level_ts", "source", "level", "timestamp"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    timestamp = Column(DateTime, nullable=False, index=True)
    source = Column(String(255), nullable=False)
    level = Column(String(20), nullable=False)  # INFO, WARN, ERROR, CRITICAL
    message = Column(Text, nullable=False)
    metadata_json = Column(Text, nullable=True)
    is_anomaly = Column(Boolean, nullable=False, default=False)
    anomaly_score = Column(Float, nullable=True)
    created_at = Column(
        DateTime, nullable=False, default=lambda: datetime.now(timezone.utc)
    )

    def __repr__(self) -> str:
        return (
            f"<LogEntry id={self.id} level={self.level!r} source={self.source!r}>"
        )
