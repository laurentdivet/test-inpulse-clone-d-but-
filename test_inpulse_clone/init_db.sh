#!/usr/bin/env bash
# ==========================================================
# 🚀 Inpulse-AI Clone - Initialisation Base de Données MySQL
# ==========================================================
# Ce script crée la base, l'utilisateur, attribue les droits,
# puis initialise les tables SQLAlchemy.
# Idempotent : il ne recrée rien s'il existe déjà.
# ==========================================================

set -e  # Arrêt sur erreur
echo "🔧 Initialisation de la base Inpulse-AI Clone..."

# Charger les variables du .env
if [ -f backend/.env ]; then
    export $(grep -v '^#' backend/.env | xargs)
else
    echo "❌ Fichier backend/.env introuvable."
    exit 1
fi

# Valeurs par défaut si absentes
DB_USER=${DB_USER:-inpulse_user}
DB_PASSWORD=${DB_PASSWORD:-MonMotDePasseInpulse2025!}
DB_NAME=${DB_NAME:-inpulse}
DB_HOST=${DB_HOST:-localhost}
DB_PORT=${DB_PORT:-3306}

# Étape 1️⃣ — Création de la base et de l'utilisateur
echo "📦 Vérification / création de la base et de l'utilisateur MySQL..."

mysql -u root -p <<MYSQL_SCRIPT
CREATE DATABASE IF NOT EXISTS ${DB_NAME}
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_general_ci;

CREATE USER IF NOT EXISTS '${DB_USER}'@'${DB_HOST}'
  IDENTIFIED BY '${DB_PASSWORD}';

GRANT ALL PRIVILEGES ON ${DB_NAME}.* TO '${DB_USER}'@'${DB_HOST}';
FLUSH PRIVILEGES;
MYSQL_SCRIPT

echo "✅ Base '${DB_NAME}' et utilisateur '${DB_USER}' prêts."

# Étape 2️⃣ — Initialisation des tables SQLAlchemy
echo "🧱 Création des tables via SQLAlchemy..."
source backend/venv/bin/activate

python - <<PYTHON_SCRIPT
from backend.db import Base, engine
import backend.models  # importe tous les modèles
print("🔨 Création des tables...")
Base.metadata.create_all(bind=engine)
print("✅ Tables créées ou déjà existantes.")
PYTHON_SCRIPT

# Étape 3️⃣ — Vérification finale
echo "🔍 Vérification de la connexion..."
mysql -u ${DB_USER} -p${DB_PASSWORD} -e "USE ${DB_NAME}; SHOW TABLES;"

echo "🎉 Initialisation terminée avec succès !"
