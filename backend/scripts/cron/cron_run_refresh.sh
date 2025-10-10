#!/bin/bash
# ==========================================================
# 💾 Inpulse-AI Clone — Cron Refresh Views
# ----------------------------------------------------------
# Rafraîchit toutes les vues SQL du dashboard
# ==========================================================

cd /Users/lolo/code/laurentdivet/dotfiles/nouveauprojet/site/test_inpulse_clone || exit 1
source venv/bin/activate

LOG_FILE="backend/logs/cron_refresh_$(date +'%Y-%m-%d').log"

echo "============================================================" >> "$LOG_FILE"
echo "[$(date '+%Y-%m-%d %H:%M:%S')] ♻️ Rafraîchissement des vues SQL..." >> "$LOG_FILE"

PYTHONPATH=. python3 backend/scripts/refresh_views.py >> "$LOG_FILE" 2>&1
STATUS=$?

if [ $STATUS -eq 0 ]; then
  echo "[$(date '+%Y-%m-%d %H:%M:%S')] ✅ Vues SQL rafraîchies avec succès." >> "$LOG_FILE"
else
  echo "[$(date '+%Y-%m-%d %H:%M:%S')] ❌ Erreur durant le rafraîchissement des vues (code $STATUS)." >> "$LOG_FILE"
fi

echo "============================================================" >> "$LOG_FILE"
echo "" >> "$LOG_FILE"
