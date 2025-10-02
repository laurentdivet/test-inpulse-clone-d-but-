import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    PROJECT_NAME: str = "Inpulse AI Clone"
    VERSION: str = "0.1.0"
    DATABASE_URL: str = os.getenv("DATABASE_URL", "mysql+mysqlconnector://root:@localhost:3306/inpulse")
    SECRET_KEY: str = os.getenv("SECRET_KEY", "changeme")
    EXPORT_TOKEN: str = os.getenv("EXPORT_TOKEN", "changeme")

settings = Settings()
