#!/usr/bin/env bash
set -euo pipefail

# -----------------------------------------------------------------------------
# 🔁 Reset complet de TOUTES les bases (prod + test) utilisées par Délice'Go
# - DB_NAME       (prod, par défaut: inpulse)
# - DB_NAME_TEST  (test, par défaut: inpulse_test)
# Recréation des tables ORM sur les deux bases.
# -----------------------------------------------------------------------------

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "${SCRIPT_DIR}/../.." && pwd)"

cd "${PROJECT_ROOT}"

echo "📂 Projet : ${PROJECT_ROOT}"

ENV_FILE="${PROJECT_ROOT}/.env"

if [[ -f "${ENV_FILE}" ]]; then
  echo "🔎 Chargement des variables depuis ${ENV_FILE}"
  set -a
  source "${ENV_FILE}"
  set +a
else
  echo "⚠️ Aucun .env trouvé à la racine, utilisation des variables d'environnement actuelles."
fi

DB_USER="${DB_USER:-inpulse}"
DB_PASSWORD="${DB_PASSWORD:-}"
DB_HOST="${DB_HOST:-127.0.0.1}"
DB_PORT="${DB_PORT:-3306}"
DB_NAME="${DB_NAME:-inpulse}"
DB_NAME_TEST="${DB_NAME_TEST:-inpulse_test}"

echo "🧩 Paramètres MySQL :"
echo "   - DB_USER      = ${DB_USER}"
echo "   - DB_HOST      = ${DB_HOST}"
echo "   - DB_PORT      = ${DB_PORT}"
echo "   - DB_NAME      = ${DB_NAME}"
echo "   - DB_NAME_TEST = ${DB_NAME_TEST}"

for DB in "${DB_NAME}" "${DB_NAME_TEST}"; do
  echo ""
  echo "🧨 Reset base : ${DB}"
  mysql -u"${DB_USER}" -p"${DB_PASSWORD}" -h "${DB_HOST}" -P "${DB_PORT}" \
    -e "DROP DATABASE IF EXISTS \`${DB}\`;"

  mysql -u"${DB_USER}" -p"${DB_PASSWORD}" -h "${DB_HOST}" -P "${DB_PORT}" \
    -e "CREATE DATABASE \`${DB}\` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"

  echo "🧱 Recréation des tables ORM dans ${DB}..."
  PYTHONPATH=. \
    python backend/scripts/ensure_all_tables.py "${DB}"
done

echo ""
echo "🎉 reset_all.sh terminé (prod + test recréés)."
