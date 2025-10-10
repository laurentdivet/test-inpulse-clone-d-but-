#!/bin/bash
# ==========================================================
# 🌙 Inpulse-AI Clone — Cron Nightly Pipeline
# ----------------------------------------------------------
# Exécute le pipeline complet (météo, dataset, modèle, forecast)
# ==========================================================

# Aller dans le répertoire du projet
cd /Users/lolo/code/laurentdivet/dotfiles/nouveauprojet/site/test_inpulse_clone || exit 1

# Activer l'environnement virtuel
source venv/bin/activate

# Fichier de log daté
LOG_FILE="backend/logs/cron_nightly_$(date +'%Y-%m-%d').log"

echo "============================================================" >> "$LOG_FILE"
echo "[$(date '+%Y-%m-%d %H:%M:%S')] 🚀 Lancement du pipeline nightly..." >> "$LOG_FILE"

# Lancer le pipeline
PYTHONPATH=. python3 backend/scripts/run_pipeline.py --type nightly --triggered_by cron >> "$LOG_FILE" 2>&1
STATUS=$?

# Vérifier le code de retour
if [ $STATUS -eq 0 ]; then
  echo "[$(date '+%Y-%m-%d %H:%M:%S')] ✅ Pipeline nightly terminé avec succès." >> "$LOG_FILE"
else
  echo "[$(date '+%Y-%m-%d %H:%M:%S')] ❌ Erreur durant le pipeline nightly (code $STATUS)." >> "$LOG_FILE"
fi

echo "============================================================" >> "$LOG_FILE"
echo "" >> "$LOG_FILE"
