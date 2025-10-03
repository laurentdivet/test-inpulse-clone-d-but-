#!/bin/bash
set -e  # stop si erreur

echo "🚀 Lancement du pipeline Inpulse-AI Clone..."

cd /Users/lolo/code/laurentdivet/dotfiles/nouveauprojet/site/inpulse-ai-clone/backend

# 1. Préparation des données (placeholder)
echo "🔄 Préparation des données..."
venv/bin/python scripts/prepare_data.py || echo "⚠️ Pas encore implémenté"

# 2. Forecast
echo "📈 Forecast (prévisions ventes)..."
venv/bin/python scripts/run_forecast.py

# 3. Refresh des vues SQL
echo "📊 Rafraîchissement des vues dashboard..."
venv/bin/python scripts/refresh_views.py

# 4. (optionnel) Notification
echo "📬 Pipeline terminé avec succès ✅"
