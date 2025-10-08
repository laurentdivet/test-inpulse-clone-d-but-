#!/usr/bin/env bash
# ============================================================
# 🕒 Script : run_pipeline_nightly.sh
# ------------------------------------------------------------
# Lancement automatique du pipeline de prévision complet
# (train_model → predict_sales → validate_schema)
#
# Usage : à placer dans un CRON
# ============================================================

# === Configuration de base ===
PROJECT_ROOT="$( cd "$( dirname "${BASH_SOURCE[0]}" )/../.." && pwd )"
BACKEND_DIR="$PROJECT_ROOT/backend"
LOG_DIR="$BACKEND_DIR/logs"
mkdir -p "$LOG_DIR"

# === Date et log ===
TIMESTAMP=$(date +"%Y-%m-%d_%H-%M-%S")
LOG_FILE="$LOG_DIR/pipeline_nightly_${TIMESTAMP}.log"

# === Activation des variables ===
export PYTHONPATH="$PROJECT_ROOT"
export PREDICT_INSERT_DB=true
export FORECAST_HORIZON_DAYS=3

echo "============================================================" | tee -a "$LOG_FILE"
echo "🌙 LANCEMENT NIGHTLY PIPELINE — $(date)" | tee -a "$LOG_FILE"
echo "============================================================" | tee -a "$LOG_FILE"

# === Étape 1 : Entraînement ===
echo "🚀 Entraînement du modèle XGBoost..." | tee -a "$LOG_FILE"
python3 "$BACKEND_DIR/scripts/train_model.py" >> "$LOG_FILE" 2>&1
if [ $? -ne 0 ]; then
  echo "💥 Échec à l'étape d'entraînement — arrêt du pipeline." | tee -a "$LOG_FILE"
  exit 1
fi

# === Étape 2 : Prédiction ===
echo "🤖 Génération des prévisions..." | tee -a "$LOG_FILE"
python3 "$BACKEND_DIR/scripts/predict_sales.py" --horizon 3 >> "$LOG_FILE" 2>&1
if [ $? -ne 0 ]; then
  echo "💥 Échec à l'étape de prédiction — arrêt du pipeline." | tee -a "$LOG_FILE"
  exit 1
fi

# === Étape 3 : Validation du schéma ===
if [ -f "$BACKEND_DIR/scripts/validate_schema.py" ]; then
  echo "🧠 Validation du schéma SQLAlchemy ↔ MySQL..." | tee -a "$LOG_FILE"
  python3 "$BACKEND_DIR/scripts/validate_schema.py" >> "$LOG_FILE" 2>&1
  if [ $? -ne 0 ]; then
    echo "⚠️  Validation schéma terminée avec avertissements." | tee -a "$LOG_FILE"
  fi
else
  echo "⚠️  Script validate_schema.py introuvable, étape ignorée." | tee -a "$LOG_FILE"
fi

echo "============================================================" | tee -a "$LOG_FILE"
echo "🏁 PIPELINE NIGHTLY TERMINÉ — $(date)" | tee -a "$LOG_FILE"
echo "📜 Log enregistré : $LOG_FILE"
echo "============================================================"
exit 0
