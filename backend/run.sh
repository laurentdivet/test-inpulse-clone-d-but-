#!/bin/bash

# Charger l'environnement virtuel
source venv/bin/activate

# Variables
APP_MODULE="main:app"
HOST="0.0.0.0"
PORT=8000
WORKERS=4

echo "🚀 Lancement de l'API Inpulse-AI Clone..."

if [ "$ENV" = "production" ]; then
    echo "🌐 Mode production"
    exec uvicorn $APP_MODULE --host $HOST --port $PORT --workers $WORKERS
else
    echo "🛠 Mode développement (reload activé)"
    exec uvicorn $APP_MODULE --host $HOST --port $PORT --reload
fi
