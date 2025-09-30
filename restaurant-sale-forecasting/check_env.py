# check_env.py
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError

# Charger le fichier .env
load_dotenv(dotenv_path=".env")

# Vérifier que la variable est bien lue
database_url = os.getenv("DATABASE_URL")
print("🔎 DATABASE_URL lu depuis .env :", database_url)

if not database_url:
    print("❌ ERREUR : DATABASE_URL n’a pas été trouvé dans ton fichier .env")
    exit(1)

# Tester la connexion à la base
try:
    engine = create_engine(database_url)
    with engine.connect() as conn:
        print("✅ Connexion réussie à la base MySQL !")

        # Exemple : tester une requête sur ti_orders
        result = conn.execute(
            text("SELECT order_id, customer_id, order_type, order_total FROM ti_orders LIMIT 5;")
        )
        rows = result.fetchall()
        if rows:
            print("📊 Exemple de données dans ti_orders :")
            for row in rows:
                print(row)
        else:
            print("⚠️ Aucune donnée trouvée dans ti_orders.")

        # Exemple : tester une requête sur osp_ospos_sales
        result = conn.execute(text("SELECT * FROM osp_ospos_sales LIMIT 5;"))
        rows = result.fetchall()
        if rows:
            print("\n📊 Exemple de données dans osp_ospos_sales :")
            for row in rows:
                print(row)
        else:
            print("⚠️ Aucune donnée trouvée dans osp_ospos_sales.")

except SQLAlchemyError as e:
    print("❌ Erreur de connexion :", e)
