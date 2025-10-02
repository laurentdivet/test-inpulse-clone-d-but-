#!/bin/bash

# 🚀 Script global pour lancer DéliceGo (backend + frontend)

# Étape 1 : tuer les anciens processus
echo "🔪 Nettoyage des serveurs déjà lancés..."
pkill -f "python.*app.py" 2>/dev/null
pkill -f "vite" 2>/dev/null
pkill -f "node.*vite" 2>/dev/null
sleep 1

# Étape 2 : lancer le backend
echo "🐍 Lancement du backend Flask (port 5000)..."
cd backend
source venv/bin/activate
./venv/bin/python app.py &
BACK_PID=$!
cd ..

# Étape 3 : lancer le frontend
echo "⚛️  Lancement du frontend React (port 3090/3091)..."
cd client
npm run dev &
FRONT_PID=$!
cd ..

# Étape 4 : afficher instructions
echo ""
echo "✅ DéliceGo est lancé !"
echo "   Backend : http://localhost:5000"
echo "   Frontend : http://localhost:3090"
echo ""
echo "Appuyez sur CTRL+C pour arrêter les deux serveurs."

# Étape 5 : attendre que les 2 tournent
wait $BACK_PID $FRONT_PID
