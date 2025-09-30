#!/bin/bash
set -e  # stop en cas d'erreur

echo "🔧 Configuration de l'environnement virtuel pour restaurant-sale-forecasting..."

# 1. Vérifier Python
if ! command -v python3 &> /dev/null
then
    echo "❌ Python3 n'est pas installé. Installe-le puis relance le script."
    exit 1
fi

# 2. Créer un environnement virtuel
if [ ! -d "venv" ]; then
    echo "📦 Création de l'environnement virtuel (venv)..."
    python3 -m venv venv
else
    echo "✅ venv déjà présent"
fi

# 3. Activer le venv
echo "⚡ Activation du venv..."
source venv/bin/activate

# 4. Mise à jour de pip
echo "⬆️  Mise à jour de pip..."
pip install --upgrade pip

# 5. Installer les dépendances
if [ -f "requirements_freeze.txt" ]; then
    echo "📥 Installation depuis requirements_freeze.txt (versions figées)..."
    pip install -r requirements_freeze.txt
else
    echo "📥 Installation depuis requirements.txt (versions récentes)..."
    pip install -r requirements.txt
fi

echo "🎉 Environnement prêt !"
echo "👉 Pour l'utiliser, tape : source venv/bin/activate"
