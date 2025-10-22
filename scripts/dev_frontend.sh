#!/usr/bin/env bash
# ==========================================================
# 🚀 Délice’Go – Script de développement local complet
# ----------------------------------------------------------
# Nettoie les ports, vérifie Node, lance backend + frontend
# avec support Chrome auto-launch (optionnel)
# ==========================================================

set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
FRONT_DIR="$PROJECT_ROOT/frontend"
NODE_REQUIRED="20.19.0"
PORTS_TO_FREE=(8000 5173)

# ==========================================================
# 🧹 1️⃣ Nettoyage des ports
# ==========================================================
echo "🧹 Nettoyage des ports en cours..."
for port in "${PORTS_TO_FREE[@]}"; do
  pid=$(lsof -ti tcp:$port || true)
  if [ -n "$pid" ]; then
    echo "⚠️  Port $port occupé par PID $pid → arrêt..."
    kill -9 $pid || true
  else
    echo "✅ Port $port libre."
  fi
done
echo "✅ Tous les ports critiques sont libres."
echo ""

# ==========================================================
# 🧩 2️⃣ Vérification version Node.js
# ==========================================================
echo "🔍 Vérification de la version de Node.js..."
NODE_VERSION=$(node -v | sed 's/v//')
if [[ "$NODE_VERSION" < "$NODE_REQUIRED" ]]; then
  echo "⚠️  Node.js $NODE_VERSION détecté. Minimum requis : $NODE_REQUIRED"
  echo "👉 Mets à jour avec : brew upgrade node"
else
  echo "✅ Node.js $NODE_VERSION OK."
fi
echo ""

# ==========================================================
# 🚀 3️⃣ Lancement du backend (FastAPI)
# ==========================================================
echo "🚀 Démarrage du backend (FastAPI)..."
cd "$PROJECT_ROOT"
bash -c "PYTHONPATH=. uvicorn backend.main:app --reload" &
BACK_PID=$!
sleep 3
echo "✅ Backend lancé (PID : $BACK_PID)"
echo ""

# ==========================================================
# 💻 4️⃣ Lancement du frontend (Vite)
# ==========================================================
echo "💻 Lancement du frontend (Vite + React)..."
cd "$FRONT_DIR"
npm run dev &
FRONT_PID=$!
sleep 3
echo "✅ Frontend lancé (PID : $FRONT_PID)"
echo ""

# ==========================================================
# 🌐 5️⃣ (Optionnel) Ouvrir automatiquement le navigateur
# ==========================================================
if command -v open >/dev/null 2>&1; then
  echo "🌍 Ouverture du navigateur..."
  open "http://localhost:5173/menu" >/dev/null 2>&1 || true
  open "http://127.0.0.1:8000/docs" >/dev/null 2>&1 || true
fi

# ==========================================================
# 🩺 6️⃣ Surveillance
# ==========================================================
echo "🩺 Délice’Go en mode développement local prêt 🚀"
echo "🔗 Frontend : http://localhost:5173/menu"
echo "🔗 Backend  : http://127.0.0.1:8000/docs"
echo ""
echo "🧠 Pour arrêter les deux services :"
echo "   kill -9 $BACK_PID $FRONT_PID"
echo "=========================================================="
wait
