"""Seed the database with realistic sample log entries and train the model."""

import os
import sys
import random
from datetime import datetime, timedelta, timezone

# Ensure project root is on the path so imports work when run as a script.
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.database import engine, SessionLocal, Base
from app.models import LogEntry, User
from app.auth import hash_password
from ml.features import extract_features
from ml.model import AnomalyModel

random.seed(42)

SOURCES = ["api-gateway", "auth-service", "payment-processor", "db-monitor"]
LEVELS = ["INFO", "WARN", "ERROR", "CRITICAL"]
LEVEL_WEIGHTS = [0.60, 0.20, 0.15, 0.05]

NORMAL_MESSAGES = {
    "INFO": [
        "Request processed successfully in {ms}ms",
        "Health check passed",
        "Cache refreshed for service {svc}",
        "User {uid} authenticated",
        "Connection pool stats: active={a}, idle={i}",
        "Scheduled job completed: {job}",
        "Deployment v{ver} rolled out",
    ],
    "WARN": [
        "Response time exceeded threshold: {ms}ms",
        "Retry attempt {n} for upstream call",
        "Disk usage at {pct}%",
        "Connection pool nearing limit: {a}/{max}",
        "Deprecated API version used by client {cid}",
    ],
    "ERROR": [
        "Failed to connect to database: connection refused",
        "Timeout waiting for response from {svc}",
        "Unhandled exception in request handler",
        "Payment processing failed for order {oid}",
        "Authentication token expired for user {uid}",
    ],
    "CRITICAL": [
        "Out of memory – service restarting",
        "Database replication lag exceeded 30s",
        "SSL certificate expires in 24h",
        "Segfault detected in worker process",
    ],
}

ANOMALOUS_MESSAGES = [
    "PANIC: fatal crash loop detected – 47 restarts in 2 minutes",
    "SEGFAULT at 0xDEADBEEF – core dumped, out of memory, fatal exception traceback",
    "Refused Refused Refused Refused Refused Refused – cascade failure across all nodes",
    "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA" * 3,
    "timeout timeout timeout timeout timeout timeout denied denied denied",
    "Failed failed FAILED – OOM killer invoked, system unresponsive, panic",
]


def _fill_template(template: str) -> str:
    """Replace simple placeholders with random values."""
    return (
        template.replace("{ms}", str(random.randint(1, 5000)))
        .replace("{svc}", random.choice(SOURCES))
        .replace("{uid}", f"user-{random.randint(1000, 9999)}")
        .replace("{a}", str(random.randint(1, 50)))
        .replace("{i}", str(random.randint(0, 20)))
        .replace("{max}", "50")
        .replace("{job}", random.choice(["cleanup", "report-gen", "index-rebuild"]))
        .replace("{ver}", f"2.{random.randint(0, 9)}.{random.randint(0, 99)}")
        .replace("{n}", str(random.randint(1, 5)))
        .replace("{pct}", str(random.randint(70, 95)))
        .replace("{cid}", f"client-{random.randint(100, 999)}")
        .replace("{oid}", f"ORD-{random.randint(10000, 99999)}")
    )


def generate_entries(count: int = 250) -> list[LogEntry]:
    """Generate a mix of normal and anomalous log entries."""
    entries: list[LogEntry] = []
    base_time = datetime.now(timezone.utc) - timedelta(days=3)

    for idx in range(count):
        # 10% chance of being an anomalous entry
        is_anomalous = random.random() < 0.10

        if is_anomalous:
            level = random.choice(["ERROR", "CRITICAL"])
            message = random.choice(ANOMALOUS_MESSAGES)
            source = random.choice(SOURCES)
            # Anomalies tend to cluster at odd hours
            hour_offset = random.choice([2, 3, 4])
            ts = base_time + timedelta(
                hours=hour_offset, minutes=random.randint(0, 5), seconds=idx
            )
        else:
            level = random.choices(LEVELS, weights=LEVEL_WEIGHTS, k=1)[0]
            message = _fill_template(random.choice(NORMAL_MESSAGES[level]))
            source = random.choice(SOURCES)
            ts = base_time + timedelta(
                hours=random.randint(6, 22),
                minutes=random.randint(0, 59),
                seconds=idx,
            )

        entries.append(
            LogEntry(
                timestamp=ts,
                source=source,
                level=level,
                message=message,
                is_anomaly=False,
                anomaly_score=None,
            )
        )

    # Sort by timestamp so time-delta features make sense
    entries.sort(key=lambda e: e.timestamp)
    return entries


def main():
    print("Creating database tables ...")
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        # Seed a default user
        if not db.query(User).filter(User.username == "admin").first():
            db.add(User(username="admin", hashed_password=hash_password("sentinel123")))
            db.commit()
            print("Default user created: admin / sentinel123")

        # Seed log entries
        existing = db.query(LogEntry).count()
        if existing == 0:
            entries = generate_entries(250)
            db.add_all(entries)
            db.commit()
            print(f"Seeded {len(entries)} log entries.")
        else:
            print(f"Database already contains {existing} log entries – skipping seed.")
            entries = db.query(LogEntry).order_by(LogEntry.timestamp).all()

        # Train and save the ML model
        print("Training anomaly detection model ...")
        features = extract_features(entries)
        model = AnomalyModel(contamination=0.10)
        model.train(features)

        model_dir = os.path.join(os.path.dirname(__file__), "..", "data")
        os.makedirs(model_dir, exist_ok=True)
        model_path = os.path.join(model_dir, "model.joblib")
        model.save_model(model_path)
        print(f"Model saved to {model_path}")

    finally:
        db.close()

    print("Seed complete.")


if __name__ == "__main__":
    main()
