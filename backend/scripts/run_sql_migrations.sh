#!/usr/bin/env bash
# =============================================================
# 🚀 Script : run_sql_migrations.sh  (v1.2-stable)
# -------------------------------------------------------------
# Exécute toutes les migrations SQL contenues dans backend/models/sql/
# dans l'ordre alphabétique, de façon idempotente et loguée.
#
# Chaque exécution est tracée dans backend/logs/sql_migrations.log
# avec horodatage et code couleur dans la console.
#
# Usage :
#   bash backend/scripts/run_sql_migrations.sh
# =============================================================

set -euo pipefail

# === Configuration connexion MySQL ===
DB_USER="inpulse"
DB_PASS="SuperMotDePasseAI2025!"
DB_HOST="127.0.0.1"
DB_NAME="inpulse"
SQL_DIR="backend/models/sql"
LOG_DIR="backend/logs"
LOG_FILE="$LOG_DIR/sql_migrations.log"

mkdir -p "$LOG_DIR"

# === Couleurs terminal ===
GREEN="\033[1;32m"
YELLOW="\033[1;33m"
RED="\033[1;31m"
BLUE="\033[1;34m"
RESET="\033[0m"

# === Fonction de log avec timestamp ===
log() {
  local color="$1"
  local level="$2"
  local msg="$3"
  local ts
  ts=$(date '+%Y-%m-%d %H:%M:%S')
  echo -e "${color}🕒 [${ts}] [${level}]${RESET} ${msg}" | tee -a "$LOG_FILE"
}

# === Début d’exécution ===
log "$BLUE" "INFO" "Exécution des migrations SQL depuis : ${SQL_DIR}"
log "$BLUE" "INFO" "Base de données : ${DB_NAME} (${DB_USER}@${DB_HOST})"

# === Boucle sur chaque fichier SQL ===
for file in $(ls "$SQL_DIR"/*.sql 2>/dev/null | sort); do
  filename=$(basename "$file")

  # 🧹 Exclusion optionnelle de fichiers déjà appliqués
  if [[ "$filename" == "cleanup_forecastdetail_index.sql" ]]; then
    log "$YELLOW" "SKIP" "Ignoré : $filename (déjà appliqué et stable)"
    continue
  fi

  log "$BLUE" "RUN" "Application de la migration : $filename"
  if mysql -u"$DB_USER" -p"$DB_PASS" -h"$DB_HOST" -D"$DB_NAME" < "$file" >>"$LOG_FILE" 2>&1; then
    log "$GREEN" "OK" "Migration réussie : $filename"
  else
    log "$RED" "ERROR" "Échec lors de l’exécution : $filename"
    exit 1
  fi
done

# === Fin d’exécution ===
log "$GREEN" "DONE" "Toutes les migrations SQL ont été exécutées avec succès."
echo -e "${GREEN}✅ Migrations terminées. Rapport complet : ${LOG_FILE}${RESET}"
