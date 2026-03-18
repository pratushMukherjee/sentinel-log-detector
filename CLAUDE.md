# Sentinel - AI Log Anomaly Detector

## Quick Start
```bash
pip install -r requirements.txt
python scripts/seed_data.py
uvicorn app.main:app --reload
```

## Run Tests
```bash
pytest tests/ -v
```

## Project Structure
- app/ - FastAPI application (routes, services, models, auth)
- ml/ - Machine learning model (Isolation Forest) and feature extraction
- scripts/ - Utility scripts (seed data, train model)
- tests/ - Test suite (pytest)
- data/ - Model artifacts (generated, git-ignored)

## Key Commands
- Seed database: `python scripts/seed_data.py`
- Retrain model: `python scripts/train_model.py`
- Run server: `uvicorn app.main:app --reload`
- Run tests: `pytest tests/ -v`
- Docker: `docker-compose up --build`

## Default Credentials
- Username: `admin`
- Password: `sentinel123`
