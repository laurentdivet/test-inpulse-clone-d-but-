# backend/scripts/prepare_data.py
import os
from dotenv import load_dotenv
from db import SessionLocal

# Charger les variables d'environnement
load_dotenv()

def prepare_data():
    """
    Étape 1 du pipeline :
    Préparation des données pour le forecast (placeholder).
    Ici tu pourras ajouter :
      - Synchronisation des ventes
      - Nettoyage des données
      - Agrégation par jour/semaine
    """
    db = SessionLocal()
    try:
        print("🔄 Préparation des données...")
        # --- Placeholder ---
        # Exemple: vérifier si des ventes existent
        count = db.execute("SELECT COUNT(*) FROM order_items").scalar()
        print(f"📊 {count} ventes trouvées en base.")
        print("✅ Données prêtes pour le forecast (placeholder).")
    except Exception as e:
        print(f"❌ Erreur préparation données : {e}")
    finally:
        db.close()

if __name__ == "__main__":
    prepare_data()
