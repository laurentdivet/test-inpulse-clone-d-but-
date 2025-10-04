#!/bin/bash
# Script incrémental d'orchestration Inpulse-AI Clone
# Exécute uniquement la préparation + prévisions (rapide, chaque heure)

set -e  # stop si erreur

# Créer dossier logs si non existant
mkdir -p logs
LOGFILE="logs/pipeline_hourly.log"

echo "🚀 Lancement du pipeline incrémental..." | tee -a "$LOGFILE"

# 1. Préparer les données
echo "📊 Préparation des données (incrémental)..." | tee -a "$LOGFILE"
venv/bin/python scripts/prepare_data.py 2>&1 | tee -a "$LOGFILE"

# 2. Générer les prévisions
echo "📈 Génération des prévisions (incrémental)..." | tee -a "$LOGFILE"
venv/bin/python scripts/run_forecast.py 2>&1 | tee -a "$LOGFILE"

echo "✅ Pipeline incrémental terminé avec succès." | tee -a "$LOGFILE"

# 3. Rotation des logs
if [ -x /usr/local/sbin/logrotate ]; then
    /usr/local/sbin/logrotate -s logrotate.status logrotate.conf || true
fi
