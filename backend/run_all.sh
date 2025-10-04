#!/bin/bash
# Script global d'orchestration Inpulse-AI Clone
# Exécute toutes les étapes du pipeline et enregistre un log en base

set -euo pipefail  # stop si erreur + variables non définies = erreur

# Créer dossier logs si non existant
mkdir -p logs
LOGFILE="logs/pipeline_nightly.log"

RUN_TYPE="nightly"
STARTED_AT=$(date -u +"%Y-%m-%dT%H:%M:%S")
STATUS="FAIL"  # défaut → FAIL, sera mis à OK si tout passe

{
    echo "🚀 Lancement du pipeline global..."

    # 1. Rafraîchir les vues SQL
    echo "🔄 Rafraîchissement des vues..."
    venv/bin/python scripts/refresh_views.py

    # 2. Préparer le dataset
    echo "📊 Préparation des données..."
    venv/bin/python scripts/prepare_data.py

    # 3. Lancer la prévision
    echo "📈 Génération des prévisions..."
    venv/bin/python scripts/run_forecast.py

    # 4. (optionnel) Rafraîchir encore les vues si prévisions insérées
    echo "🔄 Mise à jour dashboard (forecast inclus)..."
    venv/bin/python scripts/refresh_views.py

    echo "✅ Pipeline terminé avec succès."
    STATUS="OK"
} 2>&1 | tee -a "$LOGFILE"

FINISHED_AT=$(date -u +"%Y-%m-%dT%H:%M:%S")

# 5. Log du run en base
venv/bin/python scripts/log_pipeline.py "$RUN_TYPE" "$STATUS" "$STARTED_AT" "$FINISHED_AT" "$LOGFILE"

# 6. Rotation des logs (si logrotate dispo)
if [ -x /usr/local/sbin/logrotate ]; then
    /usr/local/sbin/logrotate -s logrotate.status logrotate.conf || true
fi
