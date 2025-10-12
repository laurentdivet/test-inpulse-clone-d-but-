#!/usr/bin/env bash
# ==========================================================
# 🔁 Inpulse-AI Clone — Cron Incremental Pipeline
# ----------------------------------------------------------
# Exécute les prévisions horaires (ventes récentes)
# + Notifications Slack / Email
# ==========================================================

set -euo pipefail

PROJECT_ROOT="/Users/lolo/code/laurentdivet/dotfiles/nouveauprojet/site/test_inpulse_clone"
cd "${PROJECT_ROOT}" || exit 1
source venv/bin/activate

LOG_FILE="backend/logs/cron_incremental_$(date +'%Y-%m-%d').log"

echo "============================================================" >> "$LOG_FILE"
echo "[$(date '+%Y-%m-%d %H:%M:%S')] 🔁 Lancement du pipeline incrémental..." >> "$LOG_FILE"

PYTHONPATH=. python3 backend/scripts/run_incremental.py --triggered_by hourly >> "$LOG_FILE" 2>&1
STATUS=$?

if [ $STATUS -eq 0 ]; then
  echo "[$(date '+%Y-%m-%d %H:%M:%S')] ✅ Pipeline incrémental terminé avec succès." >> "$LOG_FILE"
  PYTHONPATH=. backend/scripts/notify_all.sh success "Pipeline incrémental terminé avec succès ✅" "Inpulse-AI Clone"
else
  echo "[$(date '+%Y-%m-%d %H:%M:%S')] ❌ Erreur durant le pipeline incrémental (code $STATUS)." >> "$LOG_FILE"
  PYTHONPATH=. backend/scripts/notify_all.sh error "Erreur durant le pipeline incrémental ❌ (code $STATUS)" "Inpulse-AI Clone"
fi

echo "============================================================" >> "$LOG_FILE"
