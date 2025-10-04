from pydantic import BaseSettings
from typing import List


class Settings(BaseSettings):
PROJECT_NAME: str = "Inpulse‑AI Backend"
API_V1_STR: str = "/api"
BACKEND_CORS_ORIGINS: List[str] = ["*"]


# Security
SECRET_KEY: str = "change-me-dev-secret"
ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24
ALGORITHM: str = "HS256"


# Paths for pipeline scripts
PIPELINE_SYNC: str = "sync_sales.py"
PIPELINE_PREP: str = "prepare_dataset.py"
PIPELINE_TRAIN: str = "train_model.py"
PIPELINE_PRED: str = "predict_sales.py"
PIPELINE_RUN_ALL: str = "run_all.sh" # optionnel


class Config:
env_file = ".env"


settings = Settings()
