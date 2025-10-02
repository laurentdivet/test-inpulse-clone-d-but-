#!/bin/bash

# 🚀 Script pour relancer le serveur Flask proprement

# Étape 1 : tuer tous les processus Python qui pourraient occuper un port
echo "🔪 Arrêt des serveurs Python en cours..."
pkill -f "python.*app.py" 2>/dev/null

# Étape 2 : attendre un peu pour libérer les ports
sleep 1

# Étape 3 : activer le venv
echo "🐍 Activation de l'environnement virtuel..."
source ./venv/bin/activate

# Étape 4 : lancer Flask
echo "🚀 Lancement du backend DéliceGo sur http://localhost:5000"
exec ./venv/bin/python app.py
