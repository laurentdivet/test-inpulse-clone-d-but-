from pydantic_settings import BaseSettings
from functools import lru_cache
import os


class Settings(BaseSettings):
    """
    Configuration centrale Délice'Go / Inpulse-AI Clone.
    Toutes les variables présentes dans .env sont déclarées ici,
    sinon Pydantic bloque l'application ("extra inputs not permitted").
    """

    # ==========================================================
    # 🌍 ENVIRONNEMENT
    # ==========================================================
    APP_NAME: str = "DeliceGo API"
    ENVIRONMENT: str = "development"   # development | production | test
    DEBUG: bool = False

    # ==========================================================
    # 🔐 JWT
    # ==========================================================
    JWT_SECRET: str = "supersecret"
    JWT_ALG: str = "HS256"
    TOKEN_TTL_MIN: int = 60

    # ==========================================================
    # 🔏 EXPORTS
    # ==========================================================
    EXPORT_SIGNING_KEY: str = "export_secret"

    # ==========================================================
    # ⚙️ BASE DE DONNÉES
    # ==========================================================
    DB_USER: str = "inpulse"
    DB_PASSWORD: str = ""
    DB_HOST: str = "localhost"
    DB_PORT: int = 3306
    DB_NAME: str = "inpulse"
    DB_NAME_TEST: str = "inpulse_test"

    DATABASE_URL: str | None = None
    DATABASE_URL_LOCAL: str | None = None
    DATABASE_URL_TEST: str | None = None

    # ==========================================================
    # 🔁 PIPELINE & ML
    # ==========================================================
    UPSERT_DB: bool = False
    PREDICT_INSERT_DB: bool = False
    PIPELINE_MODE: str | None = None
    FORECAST_HORIZON_DAYS: int = 7
    TRAIN_TARGET: str = "qty"
    MODEL_DIR: str = "backend/models/ml"

    # ==========================================================
    # ☁️ OPENWEATHER
    # ==========================================================
    OPENWEATHER_API_KEY: str | None = None
    OPENWEATHER_CITY: str | None = None
    OPENWEATHER_UNITS: str = "metric"

    WEATHER_LOCATION: str | None = None
    WEATHER_UNITS: str = "metric"
    WEATHER_LANG: str = "fr"

    # ==========================================================
    # 🕒 SCHEDULER
    # ==========================================================
    SCHEDULE_HOUR: int = 3
    SCHEDULE_MINUTE: int = 0
    SCHEDULE_MODE: str = "auto"

    # ==========================================================
    # 📢 NOTIFICATIONS
    # ==========================================================
    SLACK_WEBHOOK_URL: str | None = None
    DISCORD_WEBHOOK_URL: str | None = None

    ADMIN_EMAIL: str | None = None
    ALERT_EMAILS: str | None = None

    # SMTP
    SMTP_USER: str | None = None
    SMTP_PASS: str | None = None
    SMTP_SERVER: str = "smtp.gmail.com"
    SMTP_PORT: int = 587

    # ==========================================================
    # 🛠️ DOCKER / ENV
    # ==========================================================
    PYTHONUNBUFFERED: int = 1
    TZ: str = "Europe/Paris"
    PORT: int = 8000
    UID: int = 1000
    GID: int = 1000
    MEILI_MASTER_KEY: str | None = None
    ENVIRONMENT: str = "production"

    # ==========================================================
    # 📁 CHEMINS INTERNES
    # ==========================================================
    EXPORTS_DIR: str = "backend/exports"
    FORCE_FAKE_DATA: bool = False
    LOGS_DIR: str = "backend/logs"
    TEMP_DIR: str = "backend/tmp"

    # Redis
    REDIS_URL: str | None = None

    # ==========================================================
    # 🔧 CONFIG Pydantic
    # ==========================================================
    class Config:
        # Chercher .env à la racine du projet (un niveau au-dessus de backend/)
        env_file = os.path.join(os.path.dirname(__file__), "../..", ".env")
        extra = "allow"   # IMPORTANT : accepte les variables inconnues si besoin
        env_file_encoding = "utf-8"

    # ==========================================================
    # 🗄️ URL Base de données automatique
    # ==========================================================
    @property
    def SQLALCHEMY_DATABASE_URI(self) -> str:

        # Mode test
        if os.getenv("ENVIRONMENT") == "test" or self.ENVIRONMENT == "test":
            if self.DATABASE_URL_TEST:
                return self.DATABASE_URL_TEST
            return (
                f"mysql+pymysql://{self.DB_USER}:{self.DB_PASSWORD}"
                f"@localhost:{self.DB_PORT}/{self.DB_NAME_TEST}"
            )

        # Production (Docker)
        if self.ENVIRONMENT == "production":
            if self.DATABASE_URL:
                return self.DATABASE_URL
            return (
                f"mysql+pymysql://{self.DB_USER}:{self.DB_PASSWORD}"
                f"@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
            )

        # Développement local
        if self.DATABASE_URL_LOCAL:
            return self.DATABASE_URL_LOCAL

        # Fallback local
        return (
            f"mysql+pymysql://{self.DB_USER}:{self.DB_PASSWORD}"
            f"@localhost:{self.DB_PORT}/{self.DB_NAME}"
        )


@lru_cache()
def get_settings():
    return Settings()


settings = get_settings()
