#!/usr/bin/env bash
# ============================================================
# 🧩 CRON : Vérification et nettoyage du schéma DB (Inpulse-AI)
# ------------------------------------------------------------
# Exécuté chaque nuit à 3h00 pour maintenir la cohérence ORM↔MySQL
# ============================================================

set -e
cd "$(dirname "$0")/../.."

LOG_DIR="backend/logs"
LOG_FILE="$LOG_DIR/cron_health.log"
TIMESTAMP=$(date '+%Y-%m-%d %H:%M:%S')

mkdir -p "$LOG_DIR"

echo "[$TIMESTAMP] 🧩 Démarrage du healthcheck DB..." >> "$LOG_FILE"

# 1️⃣ Nettoyage strict
PYTHONPATH=. python3 backend/scripts/run_cleanup_strict.py >> "$LOG_FILE" 2>&1

# 2️⃣ Validation stricte du schéma ORM↔DB
PYTHONPATH=. python3 backend/scripts/validate_schema.py --export-json --quiet >> "$LOG_FILE" 2>&1

echo "[$TIMESTAMP] ✅ Healthcheck DB terminé avec succès." >> "$LOG_FILE"
echo "------------------------------------------------------------" >> "$LOG_FILE"
