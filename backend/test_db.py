from sqlalchemy import create_engine, text
from db import Base, SessionLocal
import os
from dotenv import load_dotenv

# Charger .env
load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

print(f"🔌 Connexion à la base via {DATABASE_URL}")

engine = create_engine(DATABASE_URL, pool_pre_ping=True)

try:
    with engine.connect() as connection:
        # Vérifier version MySQL
        version = connection.execute(text("SELECT VERSION()")).scalar()
        print(f"✅ Connecté à MySQL version: {version}")

        # Vérifier tables existantes
        tables = connection.execute(text("SHOW TABLES")).fetchall()
        if tables:
            print("📋 Tables existantes :", [t[0] for t in tables])
        else:
            print("⚠️ Aucune table trouvée (tu dois peut-être lancer: alembic upgrade head)")
except Exception as e:
    print("❌ Erreur de connexion:", e)
