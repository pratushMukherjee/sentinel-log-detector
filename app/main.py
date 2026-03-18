"""FastAPI application entry point for Sentinel."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import engine, Base
from app.routes import auth, logs, anomalies

# Create all tables on startup
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Sentinel",
    description="AI-Powered Log Anomaly Detector",
    version="1.0.0",
)

# CORS – allow all origins during development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(logs.router)
app.include_router(anomalies.router)


@app.get("/", tags=["health"])
def health_check():
    """Basic health/readiness probe."""
    return {"status": "ok", "service": "sentinel"}
