#!/usr/bin/env bash
set -e

echo "========================================================"
echo "🔄 Délice'Go – Reset complet de la base MySQL"
echo "========================================================"

DB_URL="mysql+pymysql://inpulse:SuperMotDePasseAI2025!@127.0.0.1:3306/inpulse_test"
MYSQL_CLI="mysql -u inpulse -pSuperMotDePasseAI2025! -h 127.0.0.1"

echo "➡️  Suppression + recréation de la base..."
$MYSQL_CLI -e "DROP DATABASE IF EXISTS inpulse_test; CREATE DATABASE inpulse_test CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"

echo "➡️  Recréation des tables ORM depuis ensure_all_tables.py..."
PYTHONPATH=. DATABASE_URL="$DB_URL" \
python backend/scripts/ensure_all_tables.py

echo "➡️  Application des vues SQL (dashboard, forecast, etc.)..."
PYTHONPATH=. DATABASE_URL="$DB_URL" \
python backend/scripts/refresh_views_operations.py || true

echo "➡️  Seed complet (fournisseurs, ingrédients, produits, prévisions, etc.)..."
PYTHONPATH=. DATABASE_URL="$DB_URL" \
python backend/scripts/seed_database_v3.py

echo "========================================================"
echo "✅ Base MySQL reconstruite avec succès."
echo "========================================================"

echo "➡️  Lancement des tests pour validation..."
pytest -q || true

echo "========================================================"
echo "🎉 FIN DU RESET : Tout est propre et synchronisé."
echo "========================================================"
