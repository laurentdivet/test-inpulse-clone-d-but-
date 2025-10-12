#!/usr/bin/env bash
# ==========================================================
# ♻️ Inpulse-AI Clone — Cron Refresh Views
# ----------------------------------------------------------
# Rafraîchit toutes les vues SQL du dashboard
# + Notifications Slack / Email
# ==========================================================

set -euo pipefail

PROJECT_ROOT="/Users/lolo/code/laurentdivet/dotfiles/nouveauprojet/site/test_inpulse_clone"
cd "${PROJECT_ROOT}" || exit 1
source venv/bin/activate

LOG_FILE="backend/logs/cron_refresh_$(date +'%Y-%m-%d').log"

echo "============================================================" >> "$LOG_FILE"
echo "[$(date '+%Y-%m-%d %H:%M:%S')] ♻️ Rafraîchissement des vues SQL..." >> "$LOG_FILE"

PYTHONPATH=. python3 backend/scripts/refresh_views.py >> "$LOG_FILE" 2>&1
STATUS=$?

if [ $STATUS -eq 0 ]; then
  echo "[$(date '+%Y-%m-%d %H:%M:%S')] ✅ Vues SQL rafraîchies avec succès." >> "$LOG_FILE"
  PYTHONPATH=. backend/scripts/notify_all.sh success "Vues SQL rafraîchies avec succès ♻️" "Inpulse-AI Clone"
else
  echo "[$(date '+%Y-%m-%d %H:%M:%S')] ❌ Erreur durant le rafraîchissement des vues (code $STATUS)." >> "$LOG_FILE"
  PYTHONPATH=. backend/scripts/notify_all.sh error "Erreur durant le rafraîchissement des vues SQL ❌ (code $STATUS)" "Inpulse-AI Clone"
fi

echo "============================================================" >> "$LOG_FILE"
