#!/bin/bash
# Script incrémental d'orchestration Inpulse-AI Clone
# Exécute uniquement la préparation + prévisions (rapide, chaque heure)

set -euo pipefail  # stop si erreur + meilleure robustesse

# Créer dossier logs si non existant
mkdir -p logs
LOGFILE="logs/pipeline_hourly.log"

RUN_TYPE="hourly"
STARTED_AT=$(date -u +"%Y-%m-%dT%H:%M:%S")
STATUS="FAIL"  # par défaut, mis à OK si tout se passe bien

{
    echo "🚀 Lancement du pipeline incrémental..."

    # 1. Préparer les données
    echo "📊 Préparation des données (incrémental)..."
    venv/bin/python scripts/prepare_data.py

    # 2. Générer les prévisions
    echo "📈 Génération des prévisions (incrémental)..."
    venv/bin/python scripts/run_forecast.py

    echo "✅ Pipeline incrémental terminé avec succès."
    STATUS="OK"
} 2>&1 | tee -a "$LOGFILE"

FINISHED_AT=$(date -u +"%Y-%m-%dT%H:%M:%S")

# 3. Log du run en base
venv/bin/python scripts/log_pipeline.py "$RUN_TYPE" "$STATUS" "$STARTED_AT" "$FINISHED_AT" "$LOGFILE"

# 4. Rotation des logs (si logrotate installé)
if [ -x /usr/local/sbin/logrotate ]; then
    /usr/local/sbin/logrotate -s logrotate.status logrotate.conf || true
fi
