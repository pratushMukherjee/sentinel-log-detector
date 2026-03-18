# Sentinel - Project Plan

## Goals

Sentinel is a portfolio project that demonstrates competency in building
AI-powered IT automation and observability tools -- directly aligned with
IBM's focus on intelligent systems management and AIOps.

### Primary Objectives
1. Build a production-quality REST API for log ingestion and querying.
2. Integrate machine-learning-based anomaly detection using scikit-learn's
   Isolation Forest algorithm.
3. Demonstrate secure authentication with JWT tokens.
4. Provide a comprehensive test suite with 12+ passing tests.
5. Package the application for easy deployment via Docker.

## Architecture Decisions

### FastAPI
Selected for its automatic OpenAPI documentation, async-ready design, and
Pydantic-based validation. FastAPI is production-proven and widely adopted in
the Python ecosystem.

### SQLAlchemy + SQLite
SQLAlchemy provides a portable ORM that scales from SQLite in development to
PostgreSQL/MySQL in production without code changes. SQLite was chosen for the
default configuration so the project works out of the box with zero external
dependencies.

### Isolation Forest (scikit-learn)
Isolation Forest is an unsupervised algorithm ideal for anomaly detection on
structured feature data. It requires no labelled training data, which matches
real-world log analysis scenarios where anomalies are rare and labels are
expensive to obtain.

### JWT Authentication (PyJWT + passlib/bcrypt)
Stateless token-based authentication keeps the architecture simple while
remaining production-viable. Passwords are hashed with bcrypt.

## Tech Choices

| Layer            | Technology          | Rationale                          |
|------------------|---------------------|------------------------------------|
| Web framework    | FastAPI 0.104       | Modern, fast, OpenAPI built in     |
| ORM              | SQLAlchemy 2.0      | Mature, database-agnostic          |
| Database         | SQLite (default)    | Zero-config, portable              |
| ML               | scikit-learn 1.3    | Industry standard, well-documented |
| Auth             | PyJWT + bcrypt      | Lightweight, stateless             |
| Testing          | pytest + httpx      | De-facto Python test stack         |
| Containerisation | Docker + Compose    | Universal deployment target        |

## Feature Extraction

Each log entry is converted into a 6-dimensional feature vector:

1. **message_length** - character count of the log message
2. **level_numeric** - ordinal severity (INFO=0 ... CRITICAL=3)
3. **hour_of_day** - 0-23, captures time-of-day patterns
4. **source_encoded** - integer identifier per known service
5. **error_keyword_count** - count of error-related keywords in the message
6. **time_since_last_log** - seconds since previous log entry (burst detection)

## Database Schema

### users
| Column          | Type         | Constraints              |
|-----------------|-------------|--------------------------|
| id              | INTEGER      | PK, autoincrement        |
| username        | VARCHAR(150) | UNIQUE, NOT NULL, indexed |
| hashed_password | VARCHAR(255) | NOT NULL                 |
| created_at      | DATETIME     | NOT NULL, default now    |

### log_entries
| Column        | Type         | Constraints                     |
|---------------|-------------|---------------------------------|
| id            | INTEGER      | PK, autoincrement               |
| timestamp     | DATETIME     | NOT NULL, indexed               |
| source        | VARCHAR(255) | NOT NULL                        |
| level         | VARCHAR(20)  | NOT NULL                        |
| message       | TEXT         | NOT NULL                        |
| metadata_json | TEXT         | nullable                        |
| is_anomaly    | BOOLEAN      | NOT NULL, default False         |
| anomaly_score | FLOAT        | nullable                        |
| created_at    | DATETIME     | NOT NULL, default now           |

Composite index: `(source, level, timestamp)` for efficient filtering queries.

## API Endpoints

| Method | Path               | Auth | Description                       |
|--------|--------------------|------|-----------------------------------|
| GET    | /                  | No   | Health check                      |
| POST   | /auth/register     | No   | Create a new user                 |
| POST   | /auth/login        | No   | Obtain a JWT token                |
| POST   | /logs              | Yes  | Ingest a single log entry         |
| POST   | /logs/batch        | Yes  | Ingest multiple log entries       |
| GET    | /logs              | No   | List logs (paginated, filterable) |
| GET    | /logs/stats        | No   | Aggregated log statistics         |
| GET    | /logs/{id}         | No   | Retrieve a single log entry       |
| POST   | /anomalies/detect  | Yes  | Run anomaly detection             |
| GET    | /anomalies         | No   | List detected anomalies           |
| GET    | /anomalies/stats   | No   | Anomaly statistics                |

## Future Improvements

- **Real-time streaming**: WebSocket endpoint for live anomaly alerts.
- **PostgreSQL support**: Swap SQLite for PostgreSQL in production.
- **Model versioning**: Track and compare model versions with MLflow.
- **Dashboard UI**: React/Next.js frontend for visualization.
- **Alerting**: Integrate with PagerDuty, Slack, or email.
- **Multi-tenancy**: Scoped log access per organisation.
- **GPU-accelerated models**: Move to PyTorch for deep learning approaches
  (autoencoders, transformers) on high-volume log streams.
