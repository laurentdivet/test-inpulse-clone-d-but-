#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
==============================================================
🧪 Script : test_predict_pipeline.py
--------------------------------------------------------------
Exécute le pipeline complet de prévision de ventes :

1️⃣ Entraînement du modèle XGBoost  (train_model.py)
2️⃣ Génération des prévisions       (predict_sales.py)
3️⃣ Validation du schéma DB         (validate_schema.py)

Ce script permet de tester le pipeline complet manuellement
ou de le déclencher dans un cron "nightly".

Usage :
    PYTHONPATH=. python3 backend/scripts/test_predict_pipeline.py
==============================================================
"""

import os
import sys
import subprocess
from datetime import datetime

# ============================================================
# ⚙️ Configuration des chemins et de l’environnement
# ============================================================
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
PROJECT_ROOT = os.path.abspath(os.path.join(BACKEND_DIR, ".."))

if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# Chargement du fichier .env
from dotenv import load_dotenv
dotenv_backend = os.path.join(BACKEND_DIR, ".env")
dotenv_root = os.path.join(PROJECT_ROOT, ".env")
if os.path.exists(dotenv_backend):
    load_dotenv(dotenv_backend)
elif os.path.exists(dotenv_root):
    load_dotenv(dotenv_root)

# ============================================================
# 🧩 Fonctions utilitaires
# ============================================================
def run_step(name: str, command: str) -> bool:
    """Exécute une commande shell avec affichage clair."""
    print(f"\n{'='*60}")
    print(f"🚀 {name}")
    print(f"{'='*60}")
    result = subprocess.run(command, shell=True, text=True)
    if result.returncode == 0:
        print(f"✅ Étape réussie : {name}\n")
        return True
    else:
        print(f"💥 Erreur dans l’étape : {name}\n")
        return False

# ============================================================
# 🧠 Pipeline complet
# ============================================================
def main():
    print("==============================================================")
    print("🧪 LANCEMENT DU PIPELINE COMPLET DE PRÉVISION (TEST)")
    print("==============================================================")
    start_time = datetime.now()

    # Étape 1 : Entraînement du modèle
    if not run_step("1️⃣ Entraînement du modèle XGBoost",
                    "PYTHONPATH=. python3 backend/scripts/train_model.py"):
        sys.exit(1)

    # Étape 2 : Prédiction
    horizon = os.getenv("FORECAST_HORIZON_DAYS", "3")
    predict_cmd = f"PYTHONPATH=. python3 backend/scripts/predict_sales.py --horizon {horizon}"
    if not run_step(f"2️⃣ Prédiction des ventes (horizon={horizon} jours)", predict_cmd):
        sys.exit(1)

    # Étape 3 : Validation du schéma
    validate_script = os.path.join(BACKEND_DIR, "scripts", "validate_schema.py")
    if os.path.exists(validate_script):
        if not run_step("3️⃣ Validation du schéma SQLAlchemy ↔ MySQL",
                        f"PYTHONPATH=. python3 {validate_script}"):
            sys.exit(1)
    else:
        print("⚠️  Avertissement : validate_schema.py introuvable, étape ignorée.")

    end_time = datetime.now()
    duration = (end_time - start_time).total_seconds()
    print("==============================================================")
    print(f"🏁 Pipeline terminé avec succès en {duration:.1f} secondes.")
    print("==============================================================")

# ============================================================
# 🔗 Point d’entrée CLI
# ============================================================
if __name__ == "__main__":
    main()
