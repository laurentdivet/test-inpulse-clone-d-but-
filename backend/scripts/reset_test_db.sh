#!/usr/bin/env bash
set -euo pipefail

# -----------------------------------------------------------------------------
# 🔁 Reset complet de la base de test (inpulse_test)
# Utilise .env à la racine du projet pour récupérer DB_USER / DB_PASSWORD / DB_HOST / DB_PORT / DB_NAME_TEST
# Puis recrée toutes les tables via backend/scripts/ensure_all_tables.py
# -----------------------------------------------------------------------------

# Se placer à la racine du projet (dossier qui contient "backend/")
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "${SCRIPT_DIR}/../.." && pwd)"

cd "${PROJECT_ROOT}"

echo "📂 Projet : ${PROJECT_ROOT}"

# ------------------------------------------------------------------
# 1) Charger le .env racine s'il existe
# ------------------------------------------------------------------
ENV_FILE="${PROJECT_ROOT}/.env"

if [[ -f "${ENV_FILE}" ]]; then
  echo "🔎 Chargement des variables depuis ${ENV_FILE}"
  set -a
  # On suppose un .env de type KEY=VALUE compatible shell
  source "${ENV_FILE}"
  set +a
else
  echo "⚠️ Aucun .env trouvé à la racine, utilisation des variables d'environnement actuelles."
fi

# ------------------------------------------------------------------
# 2) Valeurs par défaut si non définies
# ------------------------------------------------------------------
DB_USER="${DB_USER:-inpulse}"
DB_PASSWORD="${DB_PASSWORD:-SuperMotDePasseAI2025!}"
DB_HOST="${DB_HOST:-127.0.0.1}"
DB_PORT="${DB_PORT:-3306}"
DB_NAME_TEST="${DB_NAME_TEST:-inpulse_test}"

echo "🧩 Paramètres MySQL test :"
echo "   - DB_USER      = ${DB_USER}"
echo "   - DB_HOST      = ${DB_HOST}"
echo "   - DB_PORT      = ${DB_PORT}"
echo "   - DB_NAME_TEST = ${DB_NAME_TEST}"

# ------------------------------------------------------------------
# 3) Drop + Create de la base de test
# ------------------------------------------------------------------
echo "🧨 DROP DATABASE IF EXISTS ${DB_NAME_TEST} ..."
mysql -u"${DB_USER}" -p"${DB_PASSWORD}" -h "${DB_HOST}" -P "${DB_PORT}" \
  -e "DROP DATABASE IF EXISTS \`${DB_NAME_TEST}\`;"

echo "🆕 CREATE DATABASE ${DB_NAME_TEST} ..."
mysql -u"${DB_USER}" -p"${DB_PASSWORD}" -h "${DB_HOST}" -P "${DB_PORT}" \
  -e "CREATE DATABASE \`${DB_NAME_TEST}\` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"

echo "✅ Base de test réinitialisée : ${DB_NAME_TEST}"

# ------------------------------------------------------------------
# 4) Recréation des tables ORM dans la base de test
#    → on force DATABASE_URL pour pointer vers la base de test
# ------------------------------------------------------------------
echo "🧱 Recréation des tables ORM dans ${DB_NAME_TEST}..."

export DATABASE_URL="mysql+pymysql://${DB_USER}:${DB_PASSWORD}@${DB_HOST}:${DB_PORT}/${DB_NAME_TEST}"

PYTHONPATH=. \
  python backend/scripts/ensure_all_tables.py

echo "🎉 reset_test_db.sh terminé avec succès."
