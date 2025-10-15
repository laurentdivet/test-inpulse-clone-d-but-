#!/usr/bin/env bash
# =============================================================
# 🚀 Script : run_sql_migrations.sh (version stable corrigée ✅)
# -------------------------------------------------------------
# Exécute toutes les migrations SQL contenues dans backend/models/sql/
# dans l'ordre alphabétique, de façon idempotente.
#
# Usage :
#   bash backend/scripts/run_sql_migrations.sh
# =============================================================

set -euo pipefail

# === Configuration de la base ===
DB_USER="inpulse"
DB_PASS="SuperMotDePasseAI2025!"
DB_HOST="127.0.0.1"
DB_NAME="inpulse"
SQL_DIR="backend/models/sql"

echo ""
echo "🔎 Exécution des migrations SQL dans $SQL_DIR ..."
echo "------------------------------------------------------------"

# === Parcours de tous les fichiers SQL dans le dossier ===
for file in "$SQL_DIR"/*.sql; do
  filename=$(basename "$file")

  # 🚫 Exclure certains fichiers déjà appliqués et stables
  if [[ "$filename" == "cleanup_forecastdetail_index.sql" ]]; then
    echo "⏭️  Ignoré : $filename (déjà appliqué et stable)"
    continue
  fi

  echo "🚀 Application de la migration : $filename"
  if mysql -u "$DB_USER" -p"$DB_PASS" -h "$DB_HOST" -D "$DB_NAME" < "$file"; then
    echo "✅ Migration appliquée avec succès : $filename"
  else
    echo "❌ Erreur lors de l’exécution de : $filename"
  fi
  echo "------------------------------------------------------------"
done

echo "🎯 Toutes les migrations SQL ont été traitées."
echo "✅ Fin du script run_sql_migrations.sh"
echo ""
