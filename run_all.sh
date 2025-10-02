#!/bin/bash
# 🚀 Script pour lancer Backend + Frontend en parallèle

# --- Backend ---
echo "⚙️ Lancement du backend..."
cd "$(dirname "$0")/backend" || exit 1
if [ -f "venv/bin/activate" ]; then
  source venv/bin/activate
else
  echo "❌ Virtualenv introuvable. Crée-le avec : python3 -m venv venv"
  exit 1
fi
python app.py > ../backend.log 2>&1 &
BACKEND_PID=$!
echo "✅ Backend lancé (PID: $BACKEND_PID, logs -> backend.log)"

# --- Frontend ---
echo "⚙️ Lancement du frontend..."
cd ../client || exit 1
if [ ! -d "node_modules" ]; then
  echo "📦 Installation des dépendances..."
  npm install
fi
npm run dev > ../frontend.log 2>&1 &
FRONTEND_PID=$!
echo "✅ Frontend lancé (PID: $FRONTEND_PID, logs -> frontend.log)"

# --- Infos ---
echo ""
echo "🌍 Backend dispo sur : http://localhost:5000/"
echo "🌍 Frontend dispo sur : http://localhost:5173/"
echo ""
echo "👉 Pour arrêter, tape : kill $BACKEND_PID $FRONTEND_PID"
