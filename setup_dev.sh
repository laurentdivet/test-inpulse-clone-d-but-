#!/bin/bash
# ==========================================================
# 🚀 Inpulse-AI Clone - Setup complet de l'environnement Dev
# ==========================================================
# Crée un environnement virtuel Python 3.13
# Installe requirements.txt + requirements-dev.txt
# Vérifie la compatibilité et la configuration du projet
# ==========================================================

set -Eeuo pipefail
trap 'echo -e "\n❌ Erreur à la ligne $LINENO — arrêt du setup."; exit 1' ERR

# === Couleurs ===
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
CYAN='\033[0;36m'
RESET='\033[0m'

echo -e "${CYAN}🚀 Initialisation de l'environnement de développement Inpulse-AI Clone...${RESET}"

# === Aller à la racine du projet ===
cd "$(dirname "$0")" || exit 1

# === Vérifier Python ===
if ! command -v python3 &>/dev/null; then
  echo -e "${RED}❌ Python3 introuvable.${RESET}"
  exit 1
fi
PY_VERSION=$(python3 --version)
echo -e "${GREEN}✅ Version Python détectée : ${PY_VERSION}${RESET}"

# === Créer le venv ===
if [ ! -d "backend/venv" ]; then
  echo -e "${YELLOW}📦 Création de l'environnement virtuel...${RESET}"
  python3 -m venv backend/venv
else
  echo -e "${GREEN}✅ Environnement virtuel déjà présent.${RESET}"
fi

# === Activer le venv ===
source backend/venv/bin/activate

# === Mise à jour pip ===
echo -e "${YELLOW}⬆️  Mise à jour de pip...${RESET}"
pip install --upgrade pip setuptools wheel --quiet
echo -e "${GREEN}✅ pip et setuptools à jour.${RESET}"

# === Installer les dépendances principales ===
if [ -f "backend/requirements.txt" ]; then
  echo -e "${YELLOW}📥 Installation des dépendances backend...${RESET}"
  pip install -r backend/requirements.txt --only-binary=:all:
else
  echo -e "${RED}❌ Fichier backend/requirements.txt introuvable.${RESET}"
  exit 1
fi

# === Installer les dépendances de développement ===
if [ -f "backend/requirements-dev.txt" ]; then
  echo -e "${YELLOW}🧪 Installation des dépendances de développement...${RESET}"
  pip install -r backend/requirements-dev.txt --only-binary=:all:
else
  echo -e "${RED}⚠️  Fichier backend/requirements-dev.txt introuvable.${RESET}"
fi

# === Vérification basique des modules clés ===
echo -e "${CYAN}🔍 Vérification des modules principaux...${RESET}"
python - <<'EOF'
import sys
try:
    import sqlalchemy
    import pydantic
    import fastapi
    print("✅ Tous les modules essentiels sont importables.")
    print(f"   SQLAlchemy: {sqlalchemy.__version__}, Pydantic: {pydantic.__version__}")
except Exception as e:
    print(f"❌ Erreur d'import : {e}")
    sys.exit(1)
EOF

# === Tests rapides Pytest (optionnel) ===
if [ -d "backend/tests" ]; then
  echo -e "${YELLOW}🧩 Lancement d’un test rapide avec Pytest...${RESET}"
  pytest -q backend/tests/test_db.py || echo "⚠️  Certains tests peuvent échouer si la base n’est pas configurée."
fi

echo -e "\n${GREEN}🎉 Environnement de développement prêt !${RESET}"
echo "👉 Active-le à tout moment avec : source backend/venv/bin/activate"
echo "👉 Lance le backend : uvicorn backend.main:app --reload"
echo "👉 Lancement global : ./run_project.sh"
