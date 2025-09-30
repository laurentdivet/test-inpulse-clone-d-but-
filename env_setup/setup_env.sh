#!/bin/bash
set -e

echo "🔧 Configuration de l'environnement virtuel..."

# 1. Vérifier Python
if ! command -v python3 &> /dev/null
then
    echo "❌ Python3 n'est pas installé."
    exit 1
fi

# 2. Créer un venv s'il n'existe pas
if [ ! -d "venv" ]; then
    echo "📦 Création de l'environnement virtuel..."
    python3 -m venv venv
else
    echo "✅ venv déjà présent"
fi

# 3. Activer le venv
echo "⚡ Activation du venv..."
source venv/bin/activate

# 4. Mise à jour pip
echo "⬆️  Mise à jour de pip..."
pip install --upgrade pip

# 5. Installer les dépendances
if [ -f "env_setup/requirements_freeze.txt" ]; then
    echo "📥 Installation depuis requirements_freeze.txt"
    pip install -r env_setup/requirements_freeze.txt
else
    echo "📥 Installation depuis requirements.txt"
    pip install -r env_setup/requirements.txt
fi

# 6. Mise à jour automatique de requirements_freeze.txt
echo "📝 Mise à jour de env_setup/requirements_freeze.txt..."
pip freeze > env_setup/requirements_freeze.txt

echo "🎉 Environnement prêt !"
echo "👉 Active-le avec : source venv/bin/activate"
