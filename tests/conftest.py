"""Shared pytest fixtures -- in-memory SQLite test database & FastAPI test client."""

import pytest
from datetime import datetime, timedelta, timezone
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient

from app.database import Base, get_db
from app.main import app
from app.models import LogEntry, User
from app.auth import hash_password

# Use StaticPool so that the same in-memory database is shared across all
# connections within a single test.  This is the standard SQLAlchemy recipe
# for testing with in-memory SQLite.
test_engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestSession = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


def override_get_db():
    db = TestSession()
    try:
        yield db
    finally:
        db.close()


# Wire the override once at module level
app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(autouse=True)
def setup_database():
    """Create all tables before each test and drop them after."""
    Base.metadata.create_all(bind=test_engine)
    yield
    Base.metadata.drop_all(bind=test_engine)


@pytest.fixture()
def db():
    """Yield a database session for direct DB access in tests."""
    session = TestSession()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture()
def client():
    """Return a FastAPI TestClient."""
    return TestClient(app)


@pytest.fixture()
def seeded_db(db):
    """Seed the test database with a user and sample log entries."""
    user = User(username="testuser", hashed_password=hash_password("testpass123"))
    db.add(user)
    db.commit()

    base_time = datetime.now(timezone.utc) - timedelta(hours=6)
    entries = []
    for i in range(30):
        entries.append(
            LogEntry(
                timestamp=base_time + timedelta(minutes=i * 5),
                source="api-gateway" if i % 2 == 0 else "auth-service",
                level="INFO" if i % 5 != 0 else "ERROR",
                message=f"Test log entry number {i}" + (
                    " failed timeout exception" if i % 5 == 0 else ""
                ),
                is_anomaly=False,
            )
        )
    db.add_all(entries)
    db.commit()
    return db


@pytest.fixture()
def auth_header(client, seeded_db):
    """Login and return an Authorization header dict."""
    resp = client.post(
        "/auth/login",
        json={"username": "testuser", "password": "testpass123"},
    )
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
