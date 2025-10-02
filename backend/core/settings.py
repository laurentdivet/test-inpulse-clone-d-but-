from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    APP_NAME: str = "InpulseAI"
    ENV: str = "dev"
    DB_URL: str = "sqlite:///./test.db"
    JWT_SECRET: str = "supersecret"
    JWT_ALG: str = "HS256"
    TOKEN_TTL_MIN: int = 60
    EXPORT_SIGNING_KEY: str = "export_secret"

    class Config:
        env_file = ".env"

settings = Settings()
