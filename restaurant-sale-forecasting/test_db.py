from sqlalchemy import create_engine, text
from dotenv import load_dotenv
import os

# Charger le fichier .env
load_dotenv()

# Construire l’URL de connexion
DATABASE_URL = os.getenv("DATABASE_URL")

# Créer l'engine SQLAlchemy
engine = create_engine(DATABASE_URL)

with engine.connect() as conn:
    print("✅ Connexion réussie avec inpulse_app !")

    # Exemple : afficher 5 commandes
    result = conn.execute(text(
        "SELECT order_id, customer_id, order_type, order_total, created_at FROM ti_orders LIMIT 5;"
    ))
    for row in result:
        print(row)
