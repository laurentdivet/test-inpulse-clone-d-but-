#!/usr/bin/env bash
# =====================================================================
# 🔁 Script : rebuild_test_db.sh (Délice’Go v12.9 ✅ FINAL STABLE+)
# ---------------------------------------------------------------------
# Recrée la base de test `inpulse_test` dans l’ordre logique complet :
#   1️⃣ Schéma principal
#   2️⃣ Tables core (Stores, MenuItems)
#   3️⃣ Tables Forecast (sales_forecasts + forecast_details)
#   4️⃣ Tables fondamentales (PipelineRuns, etc.)
#   5️⃣ Tables DeliverySlots + Customers + Orders + Items
#   6️⃣ Table Suppliers (nouveau correctif)
#   7️⃣ Modules correctifs
#   8️⃣ Vues Dashboard + Forecast
#   9️⃣ Vérification finale
#   🔟 Lancement automatique des tests pytest
# =====================================================================

set -euo pipefail

DB_USER="inpulse"
DB_PASS="SuperMotDePasseAI2025!"
DB_HOST="127.0.0.1"
DB_NAME="inpulse_test"
SQL_DIR="backend/models/sql"

# ---------------------------------------------------------------------
# 1️⃣ Réinitialisation de la base
# ---------------------------------------------------------------------
echo "🧹 Recréation complète de la base '$DB_NAME'..."
mysql -u "$DB_USER" -p"$DB_PASS" -h "$DB_HOST" -e "DROP DATABASE IF EXISTS $DB_NAME;"
mysql -u "$DB_USER" -p"$DB_PASS" -h "$DB_HOST" -e "CREATE DATABASE $DB_NAME CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
echo "✅ Base créée avec succès."
echo ""

# ---------------------------------------------------------------------
# 2️⃣ Schéma principal
# ---------------------------------------------------------------------
if [ -f "$SQL_DIR/schema_full_dump.sql" ]; then
  echo "📦 Chargement du schéma principal (schema_full_dump.sql)..."
  mysql -u "$DB_USER" -p"$DB_PASS" -h "$DB_HOST" -D "$DB_NAME" < "$SQL_DIR/schema_full_dump.sql"
else
  echo "⚠️  schema_full_dump.sql introuvable — chargement incrémental minimal..."
fi
echo ""

# ---------------------------------------------------------------------
# 3️⃣ Tables core (Stores, MenuItems)
# ---------------------------------------------------------------------
CORE_TABLES_FILE="$SQL_DIR/create_core_tables.sql"
if [ ! -f "$CORE_TABLES_FILE" ]; then
  echo "🧩 Génération automatique du fichier create_core_tables.sql..."
  cat > "$CORE_TABLES_FILE" <<'SQL'
-- =====================================================================
-- 🏗️  Script : create_core_tables.sql (Délice’Go v12.9)
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS stores (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(255) NOT NULL,
  location VARCHAR(255),
  store_type VARCHAR(50) DEFAULT 'retail',
  is_active BOOLEAN DEFAULT TRUE,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS menu_items (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(255) NOT NULL,
  ean VARCHAR(13) UNIQUE,
  category VARCHAR(100),
  supplier_id BIGINT UNSIGNED NULL,
  selling_price FLOAT NOT NULL DEFAULT 0,
  cost_price FLOAT DEFAULT 0,
  is_active BOOLEAN DEFAULT TRUE,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
SQL
fi

echo "🏪 Création explicite des tables core (stores + menu_items)..."
mysql -u "$DB_USER" -p"$DB_PASS" -h "$DB_HOST" -D "$DB_NAME" < "$CORE_TABLES_FILE"
echo ""

# ---------------------------------------------------------------------
# 4️⃣ Tables Forecast (sales_forecasts + forecast_details)
# ---------------------------------------------------------------------
FORECAST_TABLES_FILE="$SQL_DIR/create_forecast_tables.sql"
if [ ! -f "$FORECAST_TABLES_FILE" ]; then
  echo "🔮 Génération automatique du fichier create_forecast_tables.sql..."
  cat > "$FORECAST_TABLES_FILE" <<'SQL'
-- =====================================================================
-- 📈 Script : create_forecast_tables.sql (Délice’Go v12.9)
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS sales_forecasts (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  store_id BIGINT UNSIGNED,
  menu_item_id BIGINT UNSIGNED,
  date DATE NOT NULL,
  predicted_quantity FLOAT DEFAULT 0,
  predicted_revenue FLOAT DEFAULT 0,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  CONSTRAINT fk_sales_forecasts_store FOREIGN KEY (store_id)
    REFERENCES stores(id) ON DELETE SET NULL,
  CONSTRAINT fk_sales_forecasts_menu FOREIGN KEY (menu_item_id)
    REFERENCES menu_items(id) ON DELETE SET NULL,
  INDEX ix_salesforecast_date (date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS forecast_details (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  sales_forecast_id BIGINT UNSIGNED,
  store_id BIGINT UNSIGNED,
  menu_item_id BIGINT UNSIGNED,
  forecast_date DATE,
  hour SMALLINT,
  predicted_qty FLOAT DEFAULT 0,
  predicted_revenue FLOAT DEFAULT 0,
  avg_temperature FLOAT,
  weather_condition VARCHAR(50),
  confidence FLOAT DEFAULT 0,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  CONSTRAINT fk_forecastdetails_salesforecast FOREIGN KEY (sales_forecast_id)
    REFERENCES sales_forecasts(id) ON DELETE CASCADE,
  CONSTRAINT fk_forecastdetails_store FOREIGN KEY (store_id)
    REFERENCES stores(id) ON DELETE SET NULL,
  CONSTRAINT fk_forecastdetails_menu FOREIGN KEY (menu_item_id)
    REFERENCES menu_items(id) ON DELETE SET NULL,
  INDEX ix_forecastdetails_date (forecast_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
SQL
fi

echo "🔮 Création explicite des tables de prévision..."
mysql -u "$DB_USER" -p"$DB_PASS" -h "$DB_HOST" -D "$DB_NAME" < "$FORECAST_TABLES_FILE"
echo ""

# ---------------------------------------------------------------------
# 5️⃣ Tables fondamentales (PipelineRuns, etc.)
# ---------------------------------------------------------------------
echo "🏗️  Création des tables fondamentales..."
for core_file in \
  migrate_core_v10_4.sql \
  migrate_sales_forecasts_v10_4.sql \
  migrate_forecast_details_v10_4.sql \
  migrate_sales_forecasts_add_forecast_horizon_v10_8_2.sql \
  migrate_sales_harmonize_v3.sql \
  create_pipeline_runs.sql
do
  if [ -f "$SQL_DIR/$core_file" ]; then
    echo "   → $core_file"
    mysql -u "$DB_USER" -p"$DB_PASS" -h "$DB_HOST" -D "$DB_NAME" < "$SQL_DIR/$core_file"
  fi
done
echo ""

# ---------------------------------------------------------------------
# 6️⃣ Tables DeliverySlots + Customers + Orders + Items
# ---------------------------------------------------------------------
echo "🧩 Création des tables DeliverySlots + Customers + Orders + Items..."
for table_file in \
  migrate_delivery_slots_v10_6.sql \
  migrate_create_customers.sql \
  migrate_create_customer_orders.sql \
  migrate_customer_orders_v10_5.sql \
  migrate_customer_order_items_v10_5.sql
do
  if [ -f "$SQL_DIR/$table_file" ]; then
    echo "   → $table_file"
    mysql -u "$DB_USER" -p"$DB_PASS" -h "$DB_HOST" -D "$DB_NAME" < "$SQL_DIR/$table_file"
  fi
done
echo ""

# ---------------------------------------------------------------------
# 🏭 Table Suppliers (ajoutée avant dashboard_views.sql)
# ---------------------------------------------------------------------
SUPPLIERS_FILE="$SQL_DIR/create_suppliers_table.sql"
if [ ! -f "$SUPPLIERS_FILE" ]; then
  echo "🧩 Génération automatique du fichier create_suppliers_table.sql..."
  cat > "$SUPPLIERS_FILE" <<'SQL'
-- =====================================================================
-- 🏭 Table : suppliers (v12.9 minimal)
-- ---------------------------------------------------------------------
-- Fournisseurs associés aux produits (menu_items.supplier_id)
-- =====================================================================

CREATE TABLE IF NOT EXISTS suppliers (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(255) NOT NULL,
  contact_name VARCHAR(255),
  email VARCHAR(255),
  phone VARCHAR(50),
  address VARCHAR(255),
  city VARCHAR(100),
  country VARCHAR(100) DEFAULT 'France',
  is_active BOOLEAN DEFAULT TRUE,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

SELECT '✅ Table suppliers créée ou déjà existante.' AS status;
SQL
fi

echo "🏭 Création de la table suppliers..."
mysql -u "$DB_USER" -p"$DB_PASS" -h "$DB_HOST" -D "$DB_NAME" < "$SUPPLIERS_FILE"
echo ""

# ---------------------------------------------------------------------
# 7️⃣ Modules correctifs
# ---------------------------------------------------------------------
echo "🧰 Application des modules correctifs..."
for extra_file in \
  add_customer_orders_module.sql \
  fix_customer_order_items.sql \
  fix_final_schema_alignment.sql
do
  if [ -f "$SQL_DIR/$extra_file" ]; then
    echo "   → Module : $extra_file"
    mysql -u "$DB_USER" -p"$DB_PASS" -h "$DB_HOST" -D "$DB_NAME" < "$SQL_DIR/$extra_file"
  fi
done
echo ""

# ---------------------------------------------------------------------
# 8️⃣ Vues Dashboard + Forecast
# ---------------------------------------------------------------------
echo "📊 Chargement des vues Dashboard + Forecast..."
for view_file in \
  migrate_create_customer_orders_views.sql \
  migrate_customer_orders_views_v11_0.sql \
  dashboard_views.sql \
  forecast_vs_actual_view.sql \
  forecast_vs_actual_summary.sql \
  2025_10_19_add_analytics_views.sql
do
  if [ -f "$SQL_DIR/$view_file" ]; then
    echo "   → $view_file"
    mysql -u "$DB_USER" -p"$DB_PASS" -h "$DB_HOST" -D "$DB_NAME" < "$SQL_DIR/$view_file"
  fi
done
echo ""

# ---------------------------------------------------------------------
# 9️⃣ Vérification finale
# ---------------------------------------------------------------------
echo "🔍 Vérification des tables et vues créées :"
mysql -u "$DB_USER" -p"$DB_PASS" -h "$DB_HOST" -D "$DB_NAME" -e "
SHOW FULL TABLES WHERE Table_type='BASE TABLE';
SHOW FULL TABLES WHERE Table_type='VIEW';
"
echo ""
echo "✅ Base '$DB_NAME' reconstruite avec succès."
echo ""

# ---------------------------------------------------------------------
# 🔟 Lancement automatique des tests pytest
# ---------------------------------------------------------------------
if command -v pytest &> /dev/null; then
  echo "🧪 Lancement des tests automatisés..."
  pytest -q --disable-warnings || echo "⚠️  Certains tests ont échoué."
else
  echo "⚠️  Pytest non installé, tests non exécutés."
fi

echo ""
echo "🚀 Rebuild complet terminé avec succès."
