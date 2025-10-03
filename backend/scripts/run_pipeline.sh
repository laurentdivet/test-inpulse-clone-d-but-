#!/bin/bash
set -e  # stop si erreur

echo "🚀 Lancement du pipeline Inpulse-AI Clone..."

# Aller dans le dossier backend
cd /Users/lolo/code/laurentdivet/dotfiles/nouveauprojet/site/inpulse-ai-clone/backend

# Ajouter backend au PYTHONPATH pour que Python trouve db, services, models...
export PYTHONPATH=$(pwd)

# 1. Préparation des données
echo "🔄 Préparation des données..."
if ! venv/bin/python scripts/prepare_data.py; then
  echo "⚠️ Erreur dans prepare_data (pas encore implémenté ?)"
fi

# 2. Forecast
echo "📈 Forecast (prévisions ventes)..."
if ! venv/bin/python scripts/run_forecast.py; then
  echo "❌ Erreur dans run_forecast"
  exit 1
fi

# 3. Refresh des vues SQL
echo "📊 Rafraîchissement des vues dashboard..."
if ! venv/bin/python scripts/refresh_views.py; then
  echo "❌ Erreur dans refresh_views"
  exit 1
fi

# 4. (optionnel) Notification
echo "📬 Pipeline terminé avec succès ✅"
