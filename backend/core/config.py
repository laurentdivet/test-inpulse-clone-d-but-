"""
Configuration centrale du backend Inpulse-AI Clone.
Charge automatiquement les variables d’environnement depuis backend/.env.
Utilisée par tout le projet (sécurité, CORS, pipelines, météo, base de données...).
"""

import os
from typing import List, Optional
from dotenv import load_dotenv
from pydantic_settings import BaseSettings  # ✅ Pydantic v2


# === Charger explicitement le .env du backend ===
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DOTENV_PATH = os.path.join(BASE_DIR, "..", ".env")
load_dotenv(dotenv_path=DOTENV_PATH, override=True)


class Settings(BaseSettings):
    # === Informations générales ===
    PROJECT_NAME: str = "Inpulse-AI Backend"
    API_V1_STR: str = "/api"
    BACKEND_CORS_ORIGINS: List[str] = ["*"]

    # === Sécurité ===
    SECRET_KEY: str = os.getenv("SECRET_KEY", "change-me-dev-secret")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 1440))
    ALGORITHM: str = os.getenv("ALGORITHM", "HS256")

    # === Base de données ===
    DB_USER: str = os.getenv("DB_USER", "inpulse")
    DB_PASSWORD: str = os.getenv("DB_PASSWORD", "SuperMotDePasseAI2025!")
    DB_HOST: str = os.getenv("DB_HOST", "127.0.0.1")
    DB_PORT: str = os.getenv("DB_PORT", "3306")
    DB_NAME: str = os.getenv("DB_NAME", "inpulse")

    @property
    def DATABASE_URL(self) -> str:
        """Construit dynamiquement l’URL SQLAlchemy."""
        return f"mysql+pymysql://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

    # === OpenWeather (Météo) ===
    OPENWEATHER_API_KEY: Optional[str] = os.getenv("OPENWEATHER_API_KEY")
    CITY_NAME: Optional[str] = os.getenv("OPENWEATHER_CITY", "Paris")

    # === Pipelines ML ===
    PIPELINE_SYNC: str = "sync_sales.py"
    PIPELINE_PREP: str = "prepare_dataset.py"
    PIPELINE_TRAIN: str = "train_model.py"
    PIPELINE_PRED: str = "predict_sales.py"
    PIPELINE_RUN_ALL: str = "run_all.sh"  # optionnel

    # === Mode debug / environnement ===
    DEBUG: bool = os.getenv("DEBUG", "true").lower() == "true"
    ENV: str = os.getenv("ENV", "development")

    class Config:
        env_file = DOTENV_PATH
        env_file_encoding = "utf-8"


# ✅ Instance globale unique, importable partout
settings = Settings()

# 🧠 Debug optionnel (tu peux laisser ou retirer)
print(f"🔧 .env chargé depuis : {DOTENV_PATH}")
print(f"🔗 DATABASE_URL : {settings.DATABASE_URL}")
