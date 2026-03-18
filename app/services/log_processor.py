"""Log ingestion and processing logic."""

from datetime import datetime, timezone

from app.models import LogEntry
from app.schemas import LogEntryCreate

# Keywords that may indicate problematic log messages
ERROR_KEYWORDS = [
    "exception",
    "traceback",
    "failed",
    "timeout",
    "refused",
    "denied",
    "segfault",
    "oom",
    "out of memory",
    "fatal",
    "panic",
    "crash",
]


def count_error_keywords(message: str) -> int:
    """Count how many error-related keywords appear in a message."""
    lower = message.lower()
    return sum(1 for kw in ERROR_KEYWORDS if kw in lower)


def normalize_level(level: str) -> str:
    """Ensure the log level is upper-case and valid."""
    normalized = level.upper().strip()
    valid = {"INFO", "WARN", "ERROR", "CRITICAL"}
    if normalized not in valid:
        raise ValueError(f"Invalid log level: {level!r}")
    return normalized


def process_log_entry(payload: LogEntryCreate) -> LogEntry:
    """Validate, normalise, and convert an incoming payload into a LogEntry."""
    timestamp = payload.timestamp or datetime.now(timezone.utc)
    level = normalize_level(payload.level)

    return LogEntry(
        timestamp=timestamp,
        source=payload.source.strip(),
        level=level,
        message=payload.message,
        metadata_json=payload.metadata_json,
        is_anomaly=False,
        anomaly_score=None,
    )
