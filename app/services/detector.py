"""Anomaly detection service wrapping the ML model."""

import os
from typing import Optional

import numpy as np

from app.config import settings
from ml.features import extract_features
from ml.model import AnomalyModel


class AnomalyDetector:
    """High-level service that scores log entries for anomalies."""

    def __init__(self, model_path: str | None = None):
        self.model_path = model_path or settings.MODEL_PATH
        self.model = AnomalyModel()
        if os.path.exists(self.model_path):
            self.model.load_model(self.model_path)
        else:
            # No pre-trained model; will train on the fly
            self._trained = False

    def detect(
        self,
        log_entries: list,
        threshold: Optional[float] = None,
    ) -> dict:
        """Score *log_entries* and return anomaly flags and scores.

        Returns a dict with keys ``scores`` (list[float]) and
        ``is_anomaly`` (list[bool]).
        """
        threshold = threshold if threshold is not None else settings.ANOMALY_THRESHOLD
        features = extract_features(log_entries)

        if self.model.model is None:
            # Train on the provided data as a fallback
            self.model.train(features)

        scores = self.model.predict(features)
        is_anomaly = [float(s) < threshold for s in scores]

        return {
            "scores": [round(float(s), 6) for s in scores],
            "is_anomaly": is_anomaly,
        }
