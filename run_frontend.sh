#!/bin/bash
# 🚀 Script pour lancer le frontend React (Vite + Tailwind)

# Aller dans le dossier client
cd "$(dirname "$0")/client" || exit 1

# Installer les dépendances si node_modules n'existe pas
if [ ! -d "node_modules" ]; then
  echo "📦 Installation des dépendances..."
  npm install
fi

# Lancer le serveur de dev
echo "🚀 Lancement du frontend DéliceGo..."
npm run dev
