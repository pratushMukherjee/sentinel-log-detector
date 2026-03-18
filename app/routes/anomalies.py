"""Anomaly detection and query routes."""

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.database import get_db
from app.models import LogEntry, User
from app.schemas import (
    AnomalyDetectionRequest,
    AnomalyResponse,
    AnomalyStats,
    LogEntryResponse,
    LogEntryList,
)
from app.services.detector import AnomalyDetector

router = APIRouter(prefix="/anomalies", tags=["anomalies"])


@router.post("/detect", response_model=AnomalyResponse, status_code=status.HTTP_200_OK)
def detect_anomalies(
    payload: AnomalyDetectionRequest,
    db: Session = Depends(get_db),
    _current_user: User = Depends(get_current_user),
):
    """Run anomaly detection on the most recent log entries."""
    logs = (
        db.query(LogEntry)
        .order_by(LogEntry.timestamp.desc())
        .limit(payload.limit)
        .all()
    )
    if not logs:
        return AnomalyResponse(
            total_scanned=0, anomalies_found=0, anomaly_ids=[], scores=[]
        )

    detector = AnomalyDetector()
    result = detector.detect(logs, threshold=payload.threshold)

    # Persist anomaly flags back to the database
    for log_entry, score, is_anom in zip(
        logs, result["scores"], result["is_anomaly"]
    ):
        log_entry.anomaly_score = score
        log_entry.is_anomaly = is_anom
    db.commit()

    anomaly_ids = [
        log.id for log, flag in zip(logs, result["is_anomaly"]) if flag
    ]
    anomaly_scores = [
        score for score, flag in zip(result["scores"], result["is_anomaly"]) if flag
    ]

    return AnomalyResponse(
        total_scanned=len(logs),
        anomalies_found=len(anomaly_ids),
        anomaly_ids=anomaly_ids,
        scores=anomaly_scores,
    )


@router.get("/stats", response_model=AnomalyStats)
def get_anomaly_stats(db: Session = Depends(get_db)):
    """Return high-level anomaly statistics."""
    total_logs = db.query(func.count(LogEntry.id)).scalar() or 0
    total_anomalies = (
        db.query(func.count(LogEntry.id))
        .filter(LogEntry.is_anomaly == True)  # noqa: E712
        .scalar()
        or 0
    )
    anomaly_rate = (total_anomalies / total_logs * 100) if total_logs else 0.0

    source_rows = (
        db.query(LogEntry.source, func.count(LogEntry.id))
        .filter(LogEntry.is_anomaly == True)  # noqa: E712
        .group_by(LogEntry.source)
        .all()
    )
    by_source = {row[0]: row[1] for row in source_rows}

    level_rows = (
        db.query(LogEntry.level, func.count(LogEntry.id))
        .filter(LogEntry.is_anomaly == True)  # noqa: E712
        .group_by(LogEntry.level)
        .all()
    )
    by_level = {row[0]: row[1] for row in level_rows}

    return AnomalyStats(
        total_anomalies=total_anomalies,
        total_logs=total_logs,
        anomaly_rate=round(anomaly_rate, 2),
        by_source=by_source,
        by_level=by_level,
    )


@router.get("", response_model=LogEntryList)
def list_anomalies(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
):
    """List log entries that have been flagged as anomalies."""
    query = db.query(LogEntry).filter(LogEntry.is_anomaly == True)  # noqa: E712
    total = query.count()
    items = (
        query.order_by(LogEntry.timestamp.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )
    return LogEntryList(items=items, total=total, page=page, page_size=page_size)
