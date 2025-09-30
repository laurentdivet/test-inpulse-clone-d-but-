#!/bin/bash
set -e

echo "=== Restauration de D-lice-Go ==="

# Se placer dans le dossier du projet
PROJECT_DIR="/opt/inpulse-ai-clone"
if [ ! -d "$PROJECT_DIR" ]; then
    echo "⚠️  Dossier $PROJECT_DIR introuvable, création..."
    mkdir -p "$PROJECT_DIR"
    cd "$PROJECT_DIR"
    git clone git@github.com:laurentdivet/D-lice-Go.git .
else
    cd "$PROJECT_DIR"
    echo "➡️ Mise à jour du code existant"
    git fetch origin
    git reset --hard origin/main
fi

# Activer l'environnement virtuel
if [ ! -d "venv" ]; then
    echo "➡️ Création de l'environnement virtuel"
    python3 -m venv venv
fi
source venv/bin/activate

# Installer les dépendances
if [ -f "requirements.txt" ]; then
    echo "➡️ Installation des dépendances"
    pip install --upgrade pip
    pip install -r requirements.txt
else
    echo "⚠️  requirements.txt introuvable, passez à la suite"
fi

echo "✅ Restauration terminée"

