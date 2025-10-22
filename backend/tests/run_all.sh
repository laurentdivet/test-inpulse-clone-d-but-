#!/usr/bin/env bash
set -euo pipefail

echo "============================================================"
echo "🚀 Lancement du pipeline global (run_all.sh)"
echo "📂 Projet       : $(pwd)"
echo "🕒 Démarrage    : $(date -Iseconds)"
echo "============================================================"

echo "📦 Étape 1/4 : Préparation du dataset..."
python3 backend/scripts/prepare_dataset.py

echo "🧠 Étape 2/4 : Entraînement du modèle..."
python3 backend/scripts/train_xgb.py

echo "📈 Étape 3/4 : Prédictions..."
python3 backend/scripts/predict_sales.py

echo "📊 Étape 4/4 : Rafraîchissement des vues..."
python3 backend/scripts/refresh_dashboard_views.py

echo "✅ Pipeline global terminé avec succès."
