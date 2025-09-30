#!/bin/bash

# Aller dans le dossier du projet
cd /Users/lolo/code/laurentdivet/dotfiles/nouveauprojet/site/inpulse-ai-clone/restaurant-sale-forecasting

# Activer le venv
source venv/bin/activate

# Fonction de nettoyage
cleanup() {
  echo "🛑 Arrêt du serveur et nettoyage..."

  # Trouver tous les processus uvicorn liés à ce projet
  PIDS=$(ps aux | grep "uvicorn app.main:app" | grep -v grep | awk '{print $2}')

  if [ ! -z "$PIDS" ]; then
    echo "🔴 On arrête les processus uvicorn: $PIDS"
    kill -9 $PIDS
  fi

  exit 0
}

# Capturer CTRL+C
trap cleanup INT

# Si le port est déjà utilisé, on tue le process
PID=$(lsof -t -i:8002)
if [ ! -z "$PID" ]; then
  echo "🔴 Port 8002 déjà utilisé, on tue le processus $PID..."
  kill -9 $PID
fi

# Lancer uvicorn
echo "🚀 Lancement du serveur sur http://127.0.0.1:8002"
uvicorn app.main:app --reload --port 8002

