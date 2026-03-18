# Sentinel -- AI-Powered Log Anomaly Detector

An intelligent log analysis platform that ingests application logs, detects
anomalies using machine learning (Isolation Forest), and exposes a RESTful API
for querying and monitoring. Built as a portfolio project aligned with IBM's
AI-powered IT automation and observability tooling.

## Architecture

```
                        +------------------+
                        |     Client       |
                        | (curl / UI / CI) |
                        +--------+---------+
                                 |
                                 v
                        +--------+---------+
                        |     FastAPI      |
                        |   (CORS, JWT)    |
                        +--------+---------+
                                 |
              +------------------+------------------+
              |                  |                  |
              v                  v                  v
     +--------+------+  +-------+-------+  +-------+--------+
     | /auth routes  |  | /logs routes  |  | /anomalies     |
     | register      |  | CRUD, batch,  |  | detect, list,  |
     | login         |  | stats, filter |  | stats          |
     +---------------+  +-------+-------+  +-------+--------+
                                |                  |
                        +-------+-------+  +-------+--------+
                        | Log Processor |  | Anomaly        |
                        | Service       |  | Detector       |
                        +-------+-------+  +-------+--------+
                                |                  |
                        +-------+-------+  +-------+--------+
                        | SQLAlchemy    |  | Isolation      |
                        | + SQLite DB   |  | Forest Model   |
                        +---------------+  +----------------+
```

## Features

- **Log Ingestion** -- Single and batch log entry creation via REST API.
- **Anomaly Detection** -- ML-based anomaly scoring using scikit-learn's
  Isolation Forest with 6-dimensional feature extraction.
- **JWT Authentication** -- Secure endpoints with bcrypt-hashed passwords and
  stateless JWT tokens.
- **Filtering & Pagination** -- Query logs by level, source, and date range
  with paginated results.
- **Statistics** -- Aggregated views by level, source, and hour of day.
- **Seed Data** -- 250 realistic sample log entries generated on first run.
- **Docker Ready** -- Single-command deployment with Docker Compose.
- **Comprehensive Tests** -- 13 passing tests covering auth, logs, anomalies,
  the detector service, and the ML model.

## Tech Stack

| Component       | Technology            |
|-----------------|-----------------------|
| Web Framework   | FastAPI 0.104         |
| ORM             | SQLAlchemy 2.0        |
| Database        | SQLite (swappable)    |
| ML Engine       | scikit-learn 1.3      |
| Authentication  | PyJWT + bcrypt        |
| Testing         | pytest + httpx        |
| Containerisation| Docker + Compose      |

## Quick Start

```bash
# 1. Clone and enter the project
cd sentinel

# 2. Create a virtual environment (recommended)
python -m venv venv
source venv/bin/activate   # Linux/Mac
venv\Scripts\activate      # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Seed the database and train the ML model
python scripts/seed_data.py

# 5. Start the server
uvicorn app.main:app --reload
```

The API is now available at **http://localhost:8000**.
Interactive docs at **http://localhost:8000/docs**.

### Default Credentials

| Username | Password      |
|----------|---------------|
| admin    | sentinel123   |

## API Reference

| Method | Path               | Auth | Description                          |
|--------|--------------------|------|--------------------------------------|
| GET    | `/`                | No   | Health check                         |
| POST   | `/auth/register`   | No   | Create a new user account            |
| POST   | `/auth/login`      | No   | Authenticate and receive a JWT token |
| POST   | `/logs`            | Yes  | Ingest a single log entry            |
| POST   | `/logs/batch`      | Yes  | Ingest multiple log entries at once  |
| GET    | `/logs`            | No   | List logs (paginated, filterable)    |
| GET    | `/logs/stats`      | No   | Aggregated log statistics            |
| GET    | `/logs/{id}`       | No   | Retrieve a single log entry          |
| POST   | `/anomalies/detect`| Yes  | Run anomaly detection on recent logs |
| GET    | `/anomalies`       | No   | List entries flagged as anomalies    |
| GET    | `/anomalies/stats` | No   | High-level anomaly statistics        |

### Example: Login and detect anomalies

```bash
# Login
TOKEN=$(curl -s -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"sentinel123"}' | python -c "import sys,json; print(json.load(sys.stdin)['access_token'])")

# Run anomaly detection on the last 100 logs
curl -X POST http://localhost:8000/anomalies/detect \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"limit": 100}'
```

## Testing

```bash
pytest tests/ -v
```

All 13 tests should pass. Tests use an in-memory SQLite database for speed
and isolation.

## Docker

```bash
# Build and run
docker-compose up --build

# The API will be available at http://localhost:8000
```

## Project Structure

```
sentinel/
├── app/                   # FastAPI application
│   ├── main.py            # App entry point, middleware, routers
│   ├── config.py          # Centralised settings
│   ├── database.py        # SQLAlchemy engine and session
│   ├── auth.py            # JWT + bcrypt helpers
│   ├── models.py          # ORM models (User, LogEntry)
│   ├── schemas.py         # Pydantic request/response schemas
│   ├── routes/            # API route handlers
│   └── services/          # Business logic (detector, log processor)
├── ml/                    # Machine learning module
│   ├── model.py           # Isolation Forest wrapper
│   └── features.py        # Feature extraction pipeline
├── scripts/               # CLI utilities
│   ├── seed_data.py       # Database seeder + model trainer
│   └── train_model.py     # Standalone model training script
├── tests/                 # pytest test suite
├── data/                  # Model artifacts (git-ignored)
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## License

This project is provided as a portfolio demonstration. Feel free to reference
or adapt it for your own learning purposes.
