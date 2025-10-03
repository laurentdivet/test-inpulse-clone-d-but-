#!/bin/bash
# Script pour lancer la mise à jour des prévisions de ventes

cd /Users/lolo/code/laurentdivet/dotfiles/nouveauprojet/site/inpulse-ai-clone/backend

# Activer l’environnement virtuel
source venv/bin/activate

# Lancer le forecast
venv/bin/python sales_forecast.py >> /Users/lolo/forecast.log 2>&1
