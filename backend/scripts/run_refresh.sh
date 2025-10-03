#!/bin/bash
# Script pour exécuter le refresh des vues dashboard

cd "$(dirname "$0")/.."   # on remonte dans backend/
source venv/bin/activate  # active l'environnement virtuel

echo "🔄 Lancement du refresh des vues dashboard..."
python scripts/refresh_views.py
echo "✅ Refresh terminé"
