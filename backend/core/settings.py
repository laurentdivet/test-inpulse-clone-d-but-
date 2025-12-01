from pydantic_settings import BaseSettings
from functools import lru_cache
import os


class Settings(BaseSettings):
    """
    Configuration centrale Délice'Go / Inpulse-AI Clone.
    Ne charge PLUS automatiquement .env.
    Les variables exportées dans le shell PRENNENT PRIORITÉ.
    """

    # ENV
    APP_NAME: str = "DeliceGo API"
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")
    DEBUG: bool = False

    # JWT
    JWT_SECRET: str = "supersecret"
    JWT_ALG: str = "HS256"
    TOKEN_TTL_MIN: int = 60

    # EXPORT
    EXPORT_SIGNING_KEY: str = "export_secret"

    # DB
    DB_USER: str = "inpulse"
    DB_PASSWORD: str = ""
    DB_HOST: str = "localhost"
    DB_PORT: int = 3306
    DB_NAME: str = "inpulse"
    DB_NAME_TEST: str = "inpulse_test"

    DATABASE_URL: str | None = None
    DATABASE_URL_TEST: str | None = None
    DATABASE_URL_LOCAL: str | None = None

    # ML / PIPELINE
    UPSERT_DB: bool = False
    PREDICT_INSERT_DB: bool = False
    PIPELINE_MODE: str | None = None
    FORECAST_HORIZON_DAYS: int = 7
    TRAIN_TARGET: str = "qty"
    MODEL_DIR: str = "backend/models/ml"

    # WEATHER
    OPENWEATHER_API_KEY: str | None = None
    OPENWEATHER_CITY: str | None = None
    OPENWEATHER_UNITS: str = "metric"

    # SCHEDULER
    SCHEDULE_HOUR: int = 3
    SCHEDULE_MINUTE: int = 0
    SCHEDULE_MODE: str = "auto"

    # ALERTING
    SLACK_WEBHOOK_URL: str | None = None
    DISCORD_WEBHOOK_URL: str | None = None

    ADMIN_EMAIL: str | None = None
    ALERT_EMAILS: str | None = None

    SMTP_USER: str | None = None
    SMTP_PASS: str | None = None
    SMTP_SERVER: str = "smtp.gmail.com"
    SMTP_PORT: int = 587

    # INTERNAL
    PORT: int = 8000
    TZ: str = "Europe/Paris"
    EXPORTS_DIR: str = "backend/exports"
    LOGS_DIR: str = "backend/logs"
    TEMP_DIR: str = "backend/tmp"
    FORCE_FAKE_DATA: bool = False
    REDIS_URL: str | None = None

    class Config:
        # Charger .env depuis backend/ pour les tests locaux
        env_file = os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env")
        env_file_encoding = "utf-8"
        extra = "ignore"

    @property
    def SQLALCHEMY_DATABASE_URI(self) -> str:

        # Mode test explicite
        if os.getenv("ENVIRONMENT") == "test" or self.ENVIRONMENT == "test":
            if self.DATABASE_URL_TEST:
                return self.DATABASE_URL_TEST
            return f"mysql+pymysql://{self.DB_USER}:{self.DB_PASSWORD}@localhost:{self.DB_PORT}/{self.DB_NAME_TEST}"

        # Production / Docker
        if self.ENVIRONMENT == "production":
            if self.DATABASE_URL:
                return self.DATABASE_URL
            return f"mysql+pymysql://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

        # Développement local
        if self.DATABASE_URL_LOCAL:
            return self.DATABASE_URL_LOCAL

        # Fallback local dev
        return f"mysql+pymysql://{self.DB_USER}:{self.DB_PASSWORD}@localhost:{self.DB_PORT}/{self.DB_NAME}"


@lru_cache()
def get_settings():
    return Settings()


settings = get_settings()
