#!/bin/bash
# Script final d'application de TOUTES les corrections

echo "🚀 Application finale de toutes les corrections SQL..."
echo ""

cd "$(dirname "$0")/.."

echo "1️⃣ Corrections schéma (users, stores, vues customer_orders)..."
mysql -u root -proot < backend/scripts/fix_all_schema_issues.sql 2>&1 | grep -i error || echo "✅ Done"

echo ""
echo "2️⃣ Nettoyage sales_forecasts (suppression FK NULL)..."
mysql -u root -proot < backend/scripts/fix_sales_forecasts_null_fk.sql 2>&1 | grep -i error || echo "✅ Done"

echo ""
echo "3️⃣ Création vue dashboard_global (forecast)..."
mysql -u root -proot < backend/scripts/create_dashboard_global_forecast.sql 2>&1 | grep -i error || echo "✅ Done"

echo ""
echo "4️⃣ Création table pipeline_runs (inpulse_test)..."
mysql -u root -proot < backend/scripts/create_pipeline_runs_test.sql 2>&1 | grep -i error || echo "✅ Done"

echo ""
echo "🎯 TOUTES LES CORRECTIONS APPLIQUÉES !"
echo ""
echo "📊 Lancement des tests..."
cd backend
python -m pytest tests/ -v --tb=short | tail -50
