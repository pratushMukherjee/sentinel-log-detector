"""Isolation Forest anomaly detection model."""

import numpy as np
import joblib
from sklearn.ensemble import IsolationForest


class AnomalyModel:
    """Wrapper around scikit-learn's Isolation Forest."""

    def __init__(self, contamination: float = 0.1, random_state: int = 42):
        self.contamination = contamination
        self.random_state = random_state
        self.model: IsolationForest | None = None

    def train(self, features: np.ndarray) -> "AnomalyModel":
        """Fit the Isolation Forest on *features*."""
        self.model = IsolationForest(
            contamination=self.contamination,
            random_state=self.random_state,
            n_estimators=100,
        )
        self.model.fit(features)
        return self

    def predict(self, features: np.ndarray) -> np.ndarray:
        """Return anomaly scores for each row in *features*.

        Scores are the ``decision_function`` output: negative values are more
        anomalous.
        """
        if self.model is None:
            raise RuntimeError("Model has not been trained yet.")
        return self.model.decision_function(features)

    def save_model(self, path: str) -> None:
        """Persist the trained model to *path* using joblib."""
        if self.model is None:
            raise RuntimeError("No model to save – train first.")
        joblib.dump(self.model, path)

    def load_model(self, path: str) -> None:
        """Load a previously saved model from *path*."""
        self.model = joblib.load(path)
