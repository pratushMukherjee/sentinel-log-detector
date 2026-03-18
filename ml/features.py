"""Feature extraction from log entries for the ML model."""

import numpy as np

# Canonical ordering of sources for one-hot-style encoding
SOURCE_MAP = {
    "api-gateway": 0,
    "auth-service": 1,
    "payment-processor": 2,
    "db-monitor": 3,
}

LEVEL_MAP = {
    "INFO": 0,
    "WARN": 1,
    "ERROR": 2,
    "CRITICAL": 3,
}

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


def _count_error_keywords(message: str) -> int:
    lower = message.lower()
    return sum(1 for kw in ERROR_KEYWORDS if kw in lower)


def extract_features(log_entries: list) -> np.ndarray:
    """Convert a list of LogEntry objects (or dicts) into a feature matrix.

    Features per entry
    ------------------
    0  message_length          – character count of the log message
    1  level_numeric           – 0-3 ordinal severity
    2  hour_of_day             – 0-23
    3  source_encoded          – integer id for known sources (default 4)
    4  error_keyword_count     – number of error keywords in message
    5  time_since_last_log     – seconds since the previous log entry (0 for first)
    """
    rows: list[list[float]] = []
    prev_ts = None

    # Accept both ORM objects and plain dicts (handy for testing)
    for entry in log_entries:
        if isinstance(entry, dict):
            message = entry.get("message", "")
            level = entry.get("level", "INFO")
            ts = entry.get("timestamp")
            source = entry.get("source", "")
        else:
            message = entry.message
            level = entry.level
            ts = entry.timestamp
            source = entry.source

        msg_len = float(len(message))
        level_num = float(LEVEL_MAP.get(level, 0))
        hour = float(ts.hour) if ts else 0.0
        source_enc = float(SOURCE_MAP.get(source, 4))
        err_kw = float(_count_error_keywords(message))

        if prev_ts is not None and ts is not None:
            delta = abs((ts - prev_ts).total_seconds())
        else:
            delta = 0.0
        prev_ts = ts

        rows.append([msg_len, level_num, hour, source_enc, err_kw, delta])

    return np.array(rows, dtype=np.float64)
