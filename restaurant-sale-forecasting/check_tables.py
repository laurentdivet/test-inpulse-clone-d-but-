# check_tables.py
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError

# Charger le fichier .env
load_dotenv(dotenv_path=".env")

database_url = os.getenv("DATABASE_URL")
print("🔎 DATABASE_URL lu depuis .env :", database_url)

if not database_url:
    print("❌ ERREUR : DATABASE_URL n’a pas été trouvé dans ton fichier .env")
    exit(1)

engine = create_engine(database_url)

with engine.connect() as conn:
    print("✅ Connexion réussie à la base MySQL !\n")

    # Récupérer toutes les tables dans la base
    result = conn.execute(text("SHOW TABLES;"))
    tables = [row[0] for row in result.fetchall()]

    print(f"📋 {len(tables)} tables trouvées dans la base `inpulse`.\n")

    # Scanner chaque table
    for table in tables:
        print(f"--- 🔍 Vérification de la table `{table}` ---")
        try:
            result = conn.execute(text(f"SELECT * FROM {table} LIMIT 5;"))
            rows = result.fetchall()
            if rows:
                for row in rows:
                    print(row)
            else:
                print(f"⚠️ Aucune donnée trouvée dans `{table}`.")
        except SQLAlchemyError as e:
            print(f"❌ Erreur avec la table `{table}` :", e)
        print("\n")


