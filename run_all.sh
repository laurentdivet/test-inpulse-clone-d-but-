#!/bin/bash
# ==========================================================
# 🚀 Inpulse-AI Clone — Lancement complet (Backend + Frontend)
# Backend : FastAPI + Uvicorn
# Frontend : React + Vite
# ==========================================================

set -Eeuo pipefail
trap 'echo -e "\n❌ Erreur à la ligne $LINENO. Arrêt du script."; exit 1' ERR

# === Couleurs ===
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
CYAN='\033[0;36m'
RESET='\033[0m'

# === Aller à la racine du projet ===
cd "$(dirname "$0")" || exit 1
echo -e "${CYAN}🚀 Lancement global du projet Inpulse-AI Clone...${RESET}"

# ==========================================================
# BACKEND : FastAPI
# ==========================================================
if [ -d "backend" ]; then
  echo -e "${YELLOW}⚙️  Initialisation du backend...${RESET}"
  cd backend || exit 1

  # 1️⃣ Activer ou créer l'environnement virtuel
  if [ ! -d "venv" ]; then
    echo -e "${YELLOW}📦 Création de l'environnement virtuel...${RESET}"
    python3 -m venv venv
  fi

  source venv/bin/activate
  echo -e "${GREEN}✅ Environnement virtuel activé${RESET}"

  # 2️⃣ Vérifier les dépendances
  if [ ! -f "requirements.txt" ]; then
    echo -e "${RED}❌ Fichier requirements.txt introuvable.${RESET}"
    exit 1
  fi

  if ! pip show fastapi &>/dev/null; then
    echo -e "${YELLOW}📦 Installation des dépendances Python...${RESET}"
    pip install -r requirements.txt
  fi

  # 3️⃣ Ajouter backend au PYTHONPATH
  export PYTHONPATH=$(pwd):$PYTHONPATH

  # 4️⃣ Lancer FastAPI
  LOG_BACKEND="../backend.log"
  echo -e "${YELLOW}▶️  Lancement de l'API FastAPI...${RESET}"

  if [ -f "main.py" ]; then
    uvicorn main:app --host 0.0.0.0 --port 8000 --reload > "$LOG_BACKEND" 2>&1 &
  elif [ -f "app.py" ]; then
    python app.py > "$LOG_BACKEND" 2>&1 &
  else
    echo -e "${RED}❌ Aucun point d’entrée trouvé (main.py ou app.py manquant).${RESET}"
    exit 1
  fi

  BACKEND_PID=$!
  echo -e "${GREEN}✅ Backend lancé (PID: $BACKEND_PID, logs → $LOG_BACKEND)${RESET}"

  cd ..
else
  echo -e "${RED}❌ Dossier 'backend/' introuvable.${RESET}"
  exit 1
fi

# ==========================================================
# FRONTEND : React + Vite
# ==========================================================
if [ -d "client" ]; then
  echo -e "${YELLOW}⚙️  Initialisation du frontend...${RESET}"
  cd client || exit 1

  LOG_FRONTEND="../frontend.log"

  # 1️⃣ Installation des dépendances si nécessaire
  if [ ! -d "node_modules" ]; then
    echo -e "${YELLOW}📦 Installation des dépendances npm...${RESET}"
    npm install
  fi

  # 2️⃣ Vérification que vite est dispo
  if ! npx vite --version &>/dev/null; then
    echo -e "${YELLOW}📦 Installation de vite...${RESET}"
    npm install vite --save-dev
  fi

  # 3️⃣ Lancer le serveur Vite
  echo -e "${YELLOW}▶️  Lancement du serveur Vite (npm run dev)...${RESET}"
  npm run dev > "$LOG_FRONTEND" 2>&1 &
  FRONTEND_PID=$!
  echo -e "${GREEN}✅ Frontend lancé (PID: $FRONTEND_PID, logs → $LOG_FRONTEND)${RESET}"

  cd ..
else
  echo -e "${RED}⚠️  Dossier 'client/' introuvable — Frontend non lancé.${RESET}"
fi

# ==========================================================
# CLEANUP : Arrêt propre des services
# ==========================================================
cleanup() {
  echo -e "\n🛑 Arrêt des processus..."
  if [ -n "${BACKEND_PID:-}" ]; then
    kill "$BACKEND_PID" 2>/dev/null && echo "🧹 Backend arrêté (PID $BACKEND_PID)"
  fi
  if [ -n "${FRONTEND_PID:-}" ]; then
    kill "$FRONTEND_PID" 2>/dev/null && echo "🧹 Frontend arrêté (PID $FRONTEND_PID)"
  fi
  echo -e "${CYAN}👋 Tous les services sont arrêtés.${RESET}"
  exit 0
}
trap cleanup SIGINT SIGTERM

# ==========================================================
# INFOS UTILES
# ==========================================================
echo ""
echo -e "🌍 ${GREEN}Backend :${RESET} http://localhost:8000"
[ -n "${FRONTEND_PID:-}" ] && echo -e "🌍 ${GREEN}Frontend :${RESET} http://localhost:5173"
echo ""
echo "🪶 Logs : tail -f backend.log frontend.log"
echo -e "${CYAN}👉 Appuie sur Ctrl+C pour arrêter les deux serveurs proprement.${RESET}"
echo ""

wait
