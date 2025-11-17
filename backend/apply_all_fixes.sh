#!/bin/bash
# Script d'application de toutes les corrections SQL

echo "🚀 Application des corrections SQL..."

echo "1️⃣ Corrections schéma principal..."
mysql -u root -proot < backend/scripts/fix_all_schema_issues.sql

echo "2️⃣ Nettoyage sales_forecasts NULL FK..."
mysql -u root -proot < backend/scripts/fix_sales_forecasts_null_fk.sql

echo "3️⃣ Création vue dashboard_global forecast..."
mysql -u root -proot < backend/scripts/create_dashboard_global_forecast.sql

echo "✅ Toutes les corrections SQL appliquées!"
echo ""
echo "📊 Vérification rapide..."
mysql -u root -proot inpulse_test -e "
SELECT 'users cols' as check_name, COUNT(*) as count FROM information_schema.columns 
WHERE table_name='users' AND column_name IN ('full_name', 'city', 'phone')
UNION ALL
SELECT 'views created', COUNT(*) FROM information_schema.tables 
WHERE table_name LIKE 'view_customer_orders%'
UNION ALL
SELECT 'dashboard_global cols', COUNT(*) FROM information_schema.columns 
WHERE table_name='dashboard_global' AND column_name IN ('forecast_date', 'total_predicted_qty', 'total_predicted_revenue');
"
