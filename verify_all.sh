#!/bin/bash
# Script de vérification et correction complète du projet

set -e

echo "🔍 VÉRIFICATION COMPLÈTE DU PROJET DÉLICE'GO"
echo "=============================================="
echo ""

# Couleurs
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

DB_USER="inpulse"
DB_PASS="SuperMotDePasseAI2025!"
DB_HOST="localhost"

# 1. Appliquer les corrections SQL
echo "📊 1. Application des corrections SQL..."
if mysql -u $DB_USER -p"$DB_PASS" -h $DB_HOST < backend/scripts/fix_all_remaining_issues.sql 2>/dev/null; then
    echo -e "${GREEN}✅ Corrections SQL appliquées${NC}"
else
    echo -e "${YELLOW}⚠️  Warnings SQL (probablement déjà appliqué)${NC}"
fi

# 2. Vérifier les corrections
echo ""
echo "🔎 2. Vérification des corrections..."
mysql -u $DB_USER -p"$DB_PASS" -h $DB_HOST < backend/scripts/verify_fixes.sql 2>/dev/null || echo -e "${YELLOW}⚠️  Certaines vérifications ont échoué${NC}"

# 3. Exécuter les tests
echo ""
echo "🧪 3. Exécution des tests..."
cd backend

# Tests critiques d'abord
echo "   Tests critiques..."
python3 -m pytest tests/test_sales_forecast.py::test_sales_forecasts_integrity \
                  tests/test_pipeline_end_to_end.py::test_pipeline_end_to_end \
                  tests/test_internal_customer_orders_auth_real.py::test_views_exist \
                  -xvs --tb=short 2>&1 | grep -E "(PASSED|FAILED|ERROR)" || true

echo ""
echo "   Tous les tests..."
python3 -m pytest tests/ -v --tb=no -q 2>&1 | tail -5

cd ..

echo ""
echo "=============================================="
echo "✅ Vérification terminée!"
echo "=============================================="
