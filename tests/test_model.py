"""Tests for the ML model and feature extraction."""

import os
import tempfile
from datetime import datetime, timedelta, timezone

import numpy as np

from ml.features import extract_features
from ml.model import AnomalyModel


def _sample_entries(n: int = 50):
    """Create sample log-entry dicts for feature extraction tests."""
    base = datetime.now(timezone.utc) - timedelta(hours=1)
    entries = []
    for i in range(n):
        entries.append({
            "timestamp": base + timedelta(minutes=i),
            "source": "api-gateway",
            "level": "INFO" if i % 4 != 0 else "ERROR",
            "message": "ok" if i % 4 != 0 else "timeout failed exception crash",
        })
    return entries


def test_feature_extraction():
    entries = _sample_entries(20)
    features = extract_features(entries)

    assert isinstance(features, np.ndarray)
    assert features.shape == (20, 6)
    # Message lengths should all be > 0
    assert (features[:, 0] > 0).all()


def test_model_train_and_predict():
    entries = _sample_entries(60)
    features = extract_features(entries)

    model = AnomalyModel(contamination=0.1)
    model.train(features)

    scores = model.predict(features)
    assert scores.shape == (60,)

    # Verify save / load round-trip
    with tempfile.TemporaryDirectory() as tmpdir:
        path = os.path.join(tmpdir, "test_model.joblib")
        model.save_model(path)
        assert os.path.exists(path)

        model2 = AnomalyModel()
        model2.load_model(path)
        scores2 = model2.predict(features)
        np.testing.assert_array_almost_equal(scores, scores2)
