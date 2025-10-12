#!/usr/bin/env bash
# ============================================================
# 🩺 Script : fix_alembic_table.sh
# ------------------------------------------------------------
# Vérifie et corrige la table `alembic_version`
# si la colonne `version_num` est trop courte (VARCHAR(32)).
#
# 🧩 Objectif :
#   - Éviter l’erreur : "Data too long for column 'version_num'"
#   - Étendre la colonne à VARCHAR(64)
# ============================================================

set -euo pipefail

PROJECT_ROOT="/Users/lolo/code/laurentdivet/dotfiles/nouveauprojet/site/test_inpulse_clone"
ENV_FILE="${PROJECT_ROOT}/.env"

# === Charger les variables d’environnement ===
if [ -f "$ENV_FILE" ]; then
  echo "🔎 Chargement des variables depuis ${ENV_FILE}"
  set -a
  source "$ENV_FILE"
  set +a
else
  echo "⚠️ Fichier .env introuvable, utilisation des valeurs par défaut."
fi

DB_USER="${DB_USER:-inpulse}"
DB_PASSWORD="${DB_PASSWORD:-SuperMotDePasseAI2025!}"
DB_HOST="${DB_HOST:-127.0.0.1}"
DB_NAME="${DB_NAME:-inpulse}"
DB_PORT="${DB_PORT:-3306}"

echo "✅ Connexion MySQL : ${DB_USER}@${DB_HOST}:${DB_PORT}/${DB_NAME}"

# === Vérifier le type actuel de la colonne ===
CURRENT_TYPE=$(mysql -u "${DB_USER}" -p"${DB_PASSWORD}" -h "${DB_HOST}" -D "${DB_NAME}" \
  -e "SHOW COLUMNS FROM alembic_version LIKE 'version_num';" 2>/dev/null | awk 'NR==2 {print $2}')

if [ -z "$CURRENT_TYPE" ]; then
  echo "❌ Table alembic_version introuvable, rien à corriger."
  exit 0
fi

echo "🔍 Type actuel : ${CURRENT_TYPE}"

# === Correction si nécessaire ===
if [[ "$CURRENT_TYPE" == "varchar(32)"* ]]; then
  echo "🛠️  Mise à jour de version_num → VARCHAR(64)..."
  mysql -u "${DB_USER}" -p"${DB_PASSWORD}" -h "${DB_HOST}" -D "${DB_NAME}" \
    -e "ALTER TABLE alembic_version MODIFY version_num VARCHAR(64) NOT NULL;" 2>/dev/null
  echo "✅ Colonne corrigée avec succès (VARCHAR(64))"
else
  echo "✅ Aucun changement nécessaire (déjà ${CURRENT_TYPE})"
fi

echo "🏁 Vérification terminée avec succès."
