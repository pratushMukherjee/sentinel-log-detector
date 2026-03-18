"""Log entry CRUD routes."""

from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.database import get_db
from app.models import LogEntry, User
from app.schemas import (
    LogEntryCreate,
    LogEntryResponse,
    LogEntryList,
    LogBatchCreate,
    LogStats,
)
from app.services.log_processor import process_log_entry

router = APIRouter(prefix="/logs", tags=["logs"])


@router.post("", response_model=LogEntryResponse, status_code=status.HTTP_201_CREATED)
def create_log(
    payload: LogEntryCreate,
    db: Session = Depends(get_db),
    _current_user: User = Depends(get_current_user),
):
    """Ingest a single log entry."""
    entry = process_log_entry(payload)
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry


@router.post("/batch", response_model=list[LogEntryResponse], status_code=status.HTTP_201_CREATED)
def create_logs_batch(
    payload: LogBatchCreate,
    db: Session = Depends(get_db),
    _current_user: User = Depends(get_current_user),
):
    """Ingest multiple log entries in one request."""
    entries = [process_log_entry(e) for e in payload.entries]
    db.add_all(entries)
    db.commit()
    for e in entries:
        db.refresh(e)
    return entries


@router.get("/stats", response_model=LogStats)
def get_log_stats(db: Session = Depends(get_db)):
    """Return aggregated log statistics."""
    total = db.query(func.count(LogEntry.id)).scalar() or 0

    level_rows = (
        db.query(LogEntry.level, func.count(LogEntry.id))
        .group_by(LogEntry.level)
        .all()
    )
    by_level = {row[0]: row[1] for row in level_rows}

    source_rows = (
        db.query(LogEntry.source, func.count(LogEntry.id))
        .group_by(LogEntry.source)
        .all()
    )
    by_source = {row[0]: row[1] for row in source_rows}

    hour_rows = (
        db.query(
            func.strftime("%H", LogEntry.timestamp).label("hour"),
            func.count(LogEntry.id),
        )
        .group_by("hour")
        .all()
    )
    by_hour = {row[0]: row[1] for row in hour_rows}

    return LogStats(total=total, by_level=by_level, by_source=by_source, by_hour=by_hour)


@router.get("", response_model=LogEntryList)
def list_logs(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    level: Optional[str] = Query(None, pattern="^(INFO|WARN|ERROR|CRITICAL)$"),
    source: Optional[str] = None,
    start: Optional[datetime] = None,
    end: Optional[datetime] = None,
    db: Session = Depends(get_db),
):
    """List log entries with optional filtering and pagination."""
    query = db.query(LogEntry)
    if level:
        query = query.filter(LogEntry.level == level)
    if source:
        query = query.filter(LogEntry.source == source)
    if start:
        query = query.filter(LogEntry.timestamp >= start)
    if end:
        query = query.filter(LogEntry.timestamp <= end)

    total = query.count()
    items = (
        query.order_by(LogEntry.timestamp.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )
    return LogEntryList(items=items, total=total, page=page, page_size=page_size)


@router.get("/{log_id}", response_model=LogEntryResponse)
def get_log(log_id: int, db: Session = Depends(get_db)):
    """Retrieve a single log entry by ID."""
    entry = db.query(LogEntry).filter(LogEntry.id == log_id).first()
    if not entry:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Log entry not found")
    return entry
