#!/usr/bin/env python3
"""
===============================================================
 Script : prepare_dataset.py
---------------------------------------------------------------
Construit un dataset de ventes (réelles ou simulées) pour le
pipeline de prévision des ventes (Inpulse-AI Clone).

🧠 Étapes :
1️⃣ Génération de données factices (si pas de source DB)
2️⃣ Ajout de variables dérivées (jour, week-end, mois, etc.)
3️⃣ Export au format CSV dans backend/exports/
4️⃣ Retour du chemin complet (utile au pipeline et aux tests)

Une fois le pipeline validé, ce script pourra être remplacé par
une version connectée à la base (JOIN ventes + météo).
===============================================================
"""

import os
import pandas as pd
from datetime import datetime
from dotenv import load_dotenv

# ============================================================
# ⚙️  Configuration & Environnement
# ============================================================
load_dotenv()

# Racine du projet (2 niveaux au-dessus de ce script)
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
EXPORT_DIR = os.path.join(PROJECT_ROOT, "backend", "exports")

os.makedirs(EXPORT_DIR, exist_ok=True)

# ============================================================
# 1️⃣ — Génération du dataset factice
# ============================================================
def build_dataset() -> pd.DataFrame:
    """
    Construit un DataFrame de ventes simulées.
    Chaque ligne représente les ventes journalières d’un produit (SKU).
    """
    data = [
        # === Pizza Margherita ===
        {"date": "2025-10-01", "sku": "Pizza Margherita", "store_id": "A1", "qty": 42, "price": 11.5},
        {"date": "2025-10-02", "sku": "Pizza Margherita", "store_id": "A1", "qty": 39, "price": 11.5},
        {"date": "2025-10-03", "sku": "Pizza Margherita", "store_id": "A1", "qty": 44, "price": 11.5},

        # === Tiramisu ===
        {"date": "2025-10-01", "sku": "Tiramisu", "store_id": "A1", "qty": 20, "price": 5.9},
        {"date": "2025-10-02", "sku": "Tiramisu", "store_id": "A1", "qty": 22, "price": 5.9},
        {"date": "2025-10-03", "sku": "Tiramisu", "store_id": "A1", "qty": 25, "price": 5.9},

        # === Poke Bowl Saumon ===
        {"date": "2025-10-01", "sku": "Poke Bowl Saumon", "store_id": "A1", "qty": 15, "price": 13.9},
        {"date": "2025-10-02", "sku": "Poke Bowl Saumon", "store_id": "A1", "qty": 18, "price": 13.9},
        {"date": "2025-10-03", "sku": "Poke Bowl Saumon", "store_id": "A1", "qty": 16, "price": 13.9},
    ]

    df = pd.DataFrame(data)

    # === Nettoyage & enrichissement ===
    df["date"] = pd.to_datetime(df["date"])
    df["weekday"] = df["date"].dt.weekday
    df["is_weekend"] = df["weekday"].isin([5, 6]).astype(int)
    df["revenue"] = df["qty"] * df["price"]
    df["month"] = df["date"].dt.month
    df["day"] = df["date"].dt.day

    # Assurer un tri cohérent pour reproductibilité
    df = df.sort_values(["date", "sku"]).reset_index(drop=True)
    return df


# ============================================================
# 2️⃣ — Export CSV du dataset
# ============================================================
def main(output_dir: str = EXPORT_DIR) -> str:
    """
    Construit le dataset et l’exporte au format CSV dans backend/exports.
    Retourne le chemin absolu du fichier généré.
    """
    try:
        os.makedirs(output_dir, exist_ok=True)
        df = build_dataset()

        if df.empty:
            raise ValueError("❌ Le dataset généré est vide — vérifie build_dataset().")

        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        csv_name = f"dataset_sales_{timestamp}.csv"
        csv_path = os.path.join(output_dir, csv_name)

        # Sauvegarde principale
        df.to_csv(csv_path, index=False, encoding="utf-8")
        print(f"✅ Dataset généré ({len(df)} lignes) → {csv_path}")

        # Alias pour compatibilité pipeline/tests
        latest_path = os.path.join(output_dir, "dataset_sales_latest.csv")
        df.to_csv(latest_path, index=False, encoding="utf-8")
        print("📎 Alias mis à jour : dataset_sales_latest.csv")

        # Vérification de création effective
        if not os.path.isfile(csv_path):
            raise FileNotFoundError(f"❌ Fichier CSV introuvable après écriture : {csv_path}")

        return os.path.abspath(csv_path)

    except Exception as e:
        print(f"💥 Erreur lors de la génération du dataset : {e}")
        raise


# ============================================================
# 3️⃣ — CLI Debug
# ============================================================
if __name__ == "__main__":
    csv_file = main()
    print(f"📊 Fichier CSV disponible ici : {csv_file}")
