"""
Configuration centrale du backend Inpulse-AI Clone.
Utilisée par tout le projet (sécurité, CORS, pipelines, météo, base de données...).
"""

import os
from typing import List, Optional
from pydantic_settings import BaseSettings  # Pydantic v2


class Settings(BaseSettings):
    # === Informations générales ===
    PROJECT_NAME: str = "Inpulse-AI Backend"
    API_V1_STR: str = "/api"
    BACKEND_CORS_ORIGINS: List[str] = ["*"]

    # === Sécurité ===
    SECRET_KEY: str = "change-me-dev-secret"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440
    ALGORITHM: str = "HS256"

    # === Base de données ===
    DB_USER: str = "inpulse"
    DB_PASSWORD: str = "SuperMotDePasseAI2025!"
    DB_HOST: str = "127.0.0.1"
    DB_PORT: int = 3306
    DB_NAME: str = "inpulse"

    DATABASE_URL: Optional[str] = None

    @property
    def SQLALCHEMY_DATABASE_URI(self) -> str:
        """Retourne l’URL SQLAlchemy, en respectant PRIORITÉ ENVIRONNEMENT."""
        # 1️⃣ ENVIRONMENT VARIABLE exportée → toujours prioritaire
        if os.getenv("DATABASE_URL"):
            return os.getenv("DATABASE_URL")

        # 2️⃣ Variable déclarée dans le fichier .env
        if self.DATABASE_URL:
            return self.DATABASE_URL

        # 3️⃣ Reconstitution à partir des champs DB_*
        return (
            f"mysql+pymysql://{self.DB_USER}:{self.DB_PASSWORD}"
            f"@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
        )

    # === OpenWeather (Météo) ===
    OPENWEATHER_API_KEY: Optional[str] = None
    CITY_NAME: Optional[str] = "Paris"

    # === Pipelines ML ===
    PIPELINE_SYNC: str = "sync_sales.py"
    PIPELINE_PREP: str = "prepare_dataset.py"
    PIPELINE_TRAIN: str = "train_model.py"
    PIPELINE_PRED: str = "predict_sales.py"
    PIPELINE_RUN_ALL: str = "run_all.sh"

    # === Mode debug / environnement ===
    DEBUG: bool = False
    ENV: str = "development"

    class Config:
        # Permet d'utiliser un .env SANS écraser les export
        env_file = os.path.join(os.path.dirname(__file__), "..", ".env")
        env_file_encoding = "utf-8"
        extra = "allow"


# Instance unique
settings = Settings()
