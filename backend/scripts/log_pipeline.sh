#!/bin/bash
# =====================================================
# log_pipeline.sh — automatisation complète du pipeline
# Inpulse-AI Clone — Laurent Divet Edition
# =====================================================

# Paramètres
RUN_TYPE=${1:-nightly}  # nightly | hourly | manual
DATE_DIR=$(date '+%Y-%m-%d')
TIMESTAMP=$(date '+%H-%M-%S')
LOG_ROOT="logs"
LOG_DIR="$LOG_ROOT/$DATE_DIR"
mkdir -p "$LOG_DIR"

LOG_FILE="$LOG_DIR/${RUN_TYPE}_${TIMESTAMP}.log"
STARTED_AT=$(date -u +"%Y-%m-%dT%H:%M:%SZ")

echo "==============================================="
echo "🚀 Lancement du pipeline ($RUN_TYPE)"
echo "📅 Date : $DATE_DIR  🕒 Heure : $TIMESTAMP"
echo "🗂️ Log file : $LOG_FILE"
echo "-----------------------------------------------"

# Exécution du pipeline (et capture du log complet)
{
  echo "🔹 Étape 1 : Fetch weather"
  python3 backend/scripts/fetch_weather.py

  echo "🔹 Étape 2 : Préparation dataset"
  python3 backend/scripts/prepare_dataset.py

  echo "🔹 Étape 3 : Entraînement du modèle"
  python3 backend/scripts/train_model.py

  echo "🔹 Étape 4 : Prédiction des ventes"
  python3 backend/scripts/predict_sales.py

  echo "✅ Pipeline terminé avec succès."
} >> "$LOG_FILE" 2>&1

# Statut de sortie global
if [ $? -eq 0 ]; then
  STATUS="OK"
else
  STATUS="FAIL"
fi

FINISHED_AT=$(date -u +"%Y-%m-%dT%H:%M:%SZ")

# Logging en base
PYTHONPATH=backend python3 backend/scripts/log_pipeline.py "$RUN_TYPE" "$STATUS" "$STARTED_AT" "$FINISHED_AT" "$LOG_FILE"

echo "-----------------------------------------------"
echo "📊 Statut final : $STATUS"
echo "🕒 Terminé à : $FINISHED_AT"
echo "==============================================="

# === ARCHIVAGE AUTOMATIQUE (facultatif) ===
# Supprime les logs de plus de 7 jours pour éviter la surcharge
find "$LOG_ROOT" -type d -mtime +7 -exec rm -rf {} \; 2>/dev/null
