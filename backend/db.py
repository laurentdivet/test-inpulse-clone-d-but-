"""
Connexion MySQL avec SQLAlchemy.
Chargement automatique via .env.
Structure alignée sur les bonnes pratiques Inpulse-AI.
"""

import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from dotenv import load_dotenv


# =========================================================
# 🔹 Chargement des variables d’environnement
# =========================================================
load_dotenv()

DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_NAME = os.getenv("DB_NAME", "inpulse")

# URL SQLAlchemy complète
DATABASE_URL = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"


# =========================================================
# 🔹 Initialisation du moteur SQLAlchemy
# =========================================================
engine = create_engine(
    DATABASE_URL,
    echo=os.getenv("DEBUG", "False").lower() == "true",  # logs SQL conditionnels
    pool_pre_ping=True,   # vérifie les connexions avant chaque requête
    pool_recycle=3600,    # recycle toutes les heures (bon pour MySQL)
    pool_size=10,         # taille du pool de connexions
    max_overflow=20       # connexions supplémentaires si besoin
)

# Session locale (indépendante par thread / requête)
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# Base déclarative pour tous les modèles
Base = declarative_base()


# =========================================================
# 🔹 Dépendance FastAPI standard
# =========================================================
def get_db():
    """
    Fournit une session DB à chaque requête FastAPI.
    Exemple :
        @router.get("/items")
        def list_items(db: Session = Depends(get_db)):
            return db.query(Item).all()
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# =========================================================
# 🔹 Utilisation directe (mode script)
# =========================================================
if __name__ == "__main__":
    try:
        import models  # importe models/__init__.py → enregistre toutes les tables
        print("🔧 Création des tables dans la base (si non existantes)...")
        Base.metadata.create_all(bind=engine)
        print(f"✅ Base de données prête sur : {DATABASE_URL}")
    except Exception as e:
        print(f"❌ Erreur d’initialisation de la base : {e}")
