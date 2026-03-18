"""Application configuration settings."""

import os


class Settings:
    """Central configuration for the Sentinel application."""

    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./sentinel.db")
    SECRET_KEY: str = os.getenv("SECRET_KEY", "sentinel-secret-key-change-in-production")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    MODEL_PATH: str = os.getenv("MODEL_PATH", "data/model.joblib")
    ANOMALY_THRESHOLD: float = float(os.getenv("ANOMALY_THRESHOLD", "-0.3"))
    DEFAULT_PAGE_SIZE: int = 50
    MAX_PAGE_SIZE: int = 200


settings = Settings()
