# backend/test_db_connection.py
from sqlalchemy import text
from db import engine, SessionLocal, Base
import models  # charge __init__.py -> enregistre toutes les tables

def main():
    # Vérification de la connexion
    try:
        with engine.connect() as connection:
            result = connection.execute(text("SELECT 1")).scalar()
            print(f"✅ Connexion DB OK, SELECT 1 -> {result}")
    except Exception as e:
        print(f"❌ Erreur de connexion à la DB : {e}")
        return

    # Vérification des tables connues par SQLAlchemy
    try:
        tables = Base.metadata.tables.keys()
        print(f"📦 {len(tables)} tables détectées :")
        for t in sorted(tables):
            print(f"   - {t}")
    except Exception as e:
        print(f"❌ Erreur de lecture des modèles : {e}")
        return

    # Test d’une session ORM
    try:
        db = SessionLocal()
        db.execute(text("SELECT 1"))
        db.close()
        print("✅ Session ORM fonctionnelle")
    except Exception as e:
        print(f"❌ Erreur ORM : {e}")


if __name__ == "__main__":
    main()
