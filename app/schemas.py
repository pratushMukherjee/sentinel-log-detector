"""Pydantic schemas for request/response validation."""

from datetime import datetime
from typing import Optional, List

from pydantic import BaseModel, Field


# ── Auth ─────────────────────────────────────────────────────────────────────


class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=150)
    password: str = Field(..., min_length=6)


class UserResponse(BaseModel):
    id: int
    username: str
    created_at: datetime

    model_config = {"from_attributes": True}


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ── Log entries ──────────────────────────────────────────────────────────────


class LogEntryCreate(BaseModel):
    timestamp: Optional[datetime] = None
    source: str = Field(..., max_length=255)
    level: str = Field(..., pattern="^(INFO|WARN|ERROR|CRITICAL)$")
    message: str = Field(..., min_length=1)
    metadata_json: Optional[str] = None


class LogEntryResponse(BaseModel):
    id: int
    timestamp: datetime
    source: str
    level: str
    message: str
    metadata_json: Optional[str] = None
    is_anomaly: bool
    anomaly_score: Optional[float] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class LogEntryList(BaseModel):
    items: List[LogEntryResponse]
    total: int
    page: int
    page_size: int


class LogBatchCreate(BaseModel):
    entries: List[LogEntryCreate] = Field(..., min_length=1)


# ── Anomalies ────────────────────────────────────────────────────────────────


class AnomalyDetectionRequest(BaseModel):
    limit: int = Field(default=100, ge=1, le=1000)
    threshold: Optional[float] = None


class AnomalyResponse(BaseModel):
    total_scanned: int
    anomalies_found: int
    anomaly_ids: List[int]
    scores: List[float]


class AnomalyStats(BaseModel):
    total_anomalies: int
    total_logs: int
    anomaly_rate: float
    by_source: dict
    by_level: dict


class LogStats(BaseModel):
    total: int
    by_level: dict
    by_source: dict
    by_hour: dict
