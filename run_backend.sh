#!/bin/bash
# 🚀 Script pour lancer le backend Flask

# Aller dans le dossier backend
cd "$(dirname "$0")/backend" || exit 1

# Activer l'environnement virtuel
if [ -f "venv/bin/activate" ]; then
  source venv/bin/activate
else
  echo "❌ Virtualenv introuvable. Lance d'abord : python3 -m venv venv"
  exit 1
fi

# Lancer le serveur Flask
echo "🚀 Lancement du backend DéliceGo..."
python app.py
