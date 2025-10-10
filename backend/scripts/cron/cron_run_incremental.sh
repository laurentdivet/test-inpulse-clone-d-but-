#!/bin/bash
# ==========================================================
# ⏱️ Inpulse-AI Clone — Cron Incremental Pipeline
# ----------------------------------------------------------
# Exécute les prévisions horaires (ventes récentes)
# ==========================================================

cd /Users/lolo/code/laurentdivet/dotfiles/nouveauprojet/site/test_inpulse_clone || exit 1
source venv/bin/activate

LOG_FILE="backend/logs/cron_incremental_$(date +'%Y-%m-%d').log"

echo "============================================================" >> "$LOG_FILE"
echo "[$(date '+%Y-%m-%d %H:%M:%S')] 🔁 Lancement du pipeline incrémental..." >> "$LOG_FILE"

PYTHONPATH=. python3 backend/scripts/run_incremental.py --triggered_by hourly >> "$LOG_FILE" 2>&1
STATUS=$?

if [ $STATUS -eq 0 ]; then
  echo "[$(date '+%Y-%m-%d %H:%M:%S')] ✅ Pipeline incrémental terminé avec succès." >> "$LOG_FILE"
else
  echo "[$(date '+%Y-%m-%d %H:%M:%S')] ❌ Erreur durant le pipeline incrémental (code $STATUS)." >> "$LOG_FILE"
fi

echo "============================================================" >> "$LOG_FILE"
echo "" >> "$LOG_FILE"
