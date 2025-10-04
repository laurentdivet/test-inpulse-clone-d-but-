#!/bin/bash
# Script global d'orchestration Inpulse-AI Clone
# Exécute toutes les étapes du pipeline en une commande

set -e  # stop si erreur

echo "🚀 Lancement du pipeline global..."

# 1. Rafraîchir les vues SQL
echo "🔄 Rafraîchissement des vues..."
venv/bin/python scripts/refresh_views.py

# 2. Préparer le dataset
echo "📊 Préparation des données..."
venv/bin/python scripts/prepare_data.py

# 3. Lancer la prévision
echo "📈 Génération des prévisions..."
venv/bin/python scripts/run_forecast.py

# 4. (optionnel) Rafraîchir encore les vues si prévisions insérées
echo "🔄 Mise à jour dashboard (forecast inclus)..."
venv/bin/python scripts/refresh_views.py

echo "✅ Pipeline terminé avec succès."

