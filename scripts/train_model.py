"""Stand-alone script to (re)train the anomaly detection model from DB data."""

import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.database import SessionLocal
from app.models import LogEntry
from ml.features import extract_features
from ml.model import AnomalyModel


def main():
    db = SessionLocal()
    try:
        entries = db.query(LogEntry).order_by(LogEntry.timestamp).all()
        if not entries:
            print("No log entries in the database. Run seed_data.py first.")
            sys.exit(1)

        print(f"Loaded {len(entries)} log entries.")
        features = extract_features(entries)
        print(f"Feature matrix shape: {features.shape}")

        model = AnomalyModel(contamination=0.10)
        model.train(features)

        scores = model.predict(features)
        n_anomalies = int((scores < -0.3).sum())
        print(f"Anomalies detected in training data: {n_anomalies}/{len(entries)}")

        model_dir = os.path.join(os.path.dirname(__file__), "..", "data")
        os.makedirs(model_dir, exist_ok=True)
        model_path = os.path.join(model_dir, "model.joblib")
        model.save_model(model_path)
        print(f"Model saved to {model_path}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
