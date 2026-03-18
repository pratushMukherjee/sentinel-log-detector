"""Tests for the AnomalyDetector service."""

from datetime import datetime, timedelta, timezone

from app.models import LogEntry
from app.services.detector import AnomalyDetector


def _make_entries(count: int = 40, anomalous_ratio: float = 0.15):
    """Helper to create a mix of normal and anomalous LogEntry objects."""
    base_time = datetime.now(timezone.utc) - timedelta(hours=2)
    entries = []
    for i in range(count):
        is_anom = i < int(count * anomalous_ratio)
        entries.append(
            LogEntry(
                timestamp=base_time + timedelta(minutes=i * 3),
                source="api-gateway" if not is_anom else "payment-processor",
                level="INFO" if not is_anom else "CRITICAL",
                message=(
                    "Normal request processed successfully"
                    if not is_anom
                    else "PANIC fatal crash loop timeout refused OOM exception " * 3
                ),
                is_anomaly=False,
            )
        )
    return entries


def test_detector_scores_logs():
    entries = _make_entries(40)
    detector = AnomalyDetector(model_path="nonexistent_path.joblib")
    result = detector.detect(entries)

    assert "scores" in result
    assert "is_anomaly" in result
    assert len(result["scores"]) == 40
    assert len(result["is_anomaly"]) == 40
    assert all(isinstance(s, float) for s in result["scores"])


def test_detector_identifies_anomalies():
    entries = _make_entries(60, anomalous_ratio=0.15)
    detector = AnomalyDetector(model_path="nonexistent_path.joblib")
    result = detector.detect(entries, threshold=-0.1)

    # With a loose threshold the detector should flag at least some entries
    assert any(result["is_anomaly"]), "Expected at least one anomaly to be detected"
