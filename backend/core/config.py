"""
Configuration centrale du backend Inpulse-AI Clone.
Charge automatiquement les variables d’environnement depuis le fichier .env.
Utilisée par tout le projet (sécurité, CORS, pipelines, météo, base de données...).
"""

from pydantic_settings import BaseSettings  # ✅ Pydantic v2
from typing import List, Optional


class Settings(BaseSettings):
    # === Informations générales ===
    PROJECT_NAME: str = "Inpulse-AI Backend"
    API_V1_STR: str = "/api"
    BACKEND_CORS_ORIGINS: List[str] = ["*"]

    # === Sécurité ===
    SECRET_KEY: str = "change-me-dev-secret"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24h
    ALGORITHM: str = "HS256"

    # === Base de données ===
    DATABASE_URL: str = "mysql+pymysql://inpulse_app:SuperMotDePasse123!@localhost:3306/inpulse"
    DB_HOST: Optional[str] = "localhost"
    DB_USER: Optional[str] = "inpulse_app"
    DB_PASS: Optional[str] = "SuperMotDePasse123!"
    DB_NAME: Optional[str] = "inpulse"

    # === OpenWeather (Météo) ===
    OPENWEATHER_API_KEY: Optional[str] = None
    CITY_NAME: Optional[str] = "Paris"
    LAT: Optional[float] = 48.8566
    LON: Optional[float] = 2.3522

    # === Pipelines ML ===
    PIPELINE_SYNC: str = "sync_sales.py"
    PIPELINE_PREP: str = "prepare_dataset.py"
    PIPELINE_TRAIN: str = "train_model.py"
    PIPELINE_PRED: str = "predict_sales.py"
    PIPELINE_RUN_ALL: str = "run_all.sh"  # optionnel

    # === Mode debug / environnement ===
    DEBUG: bool = True
    ENV: str = "development"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


# ✅ Instance globale unique, importable partout
settings = Settings()
