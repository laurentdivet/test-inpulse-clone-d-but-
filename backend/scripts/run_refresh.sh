#!/bin/bash
set -e  # stop en cas d’erreur

echo "🚀 Lancement du refresh des vues SQL..."

cd /Users/lolo/code/laurentdivet/dotfiles/nouveauprojet/site/inpulse-ai-clone/backend

# Exécution directe du SQL
mysql -u inpulse_app -p'SuperMotDePasse123!' -D inpulse < sql/refresh_views.sql

echo "✅ Refresh des vues terminé avec succès"
