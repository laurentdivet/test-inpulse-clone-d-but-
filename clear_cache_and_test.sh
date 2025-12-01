#!/bin/bash
# Script pour nettoyer le cache Python et relancer les tests

echo "🧹 Nettoyage du cache Python..."

# Supprimer tous les fichiers .pyc
find . -type f -name "*.pyc" -delete

# Supprimer tous les dossiers __pycache__
find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null

# Supprimer le cache pytest
rm -rf .pytest_cache

echo "✅ Cache nettoyé!"
echo ""
echo "🧪 Lancement des tests..."
pytest

