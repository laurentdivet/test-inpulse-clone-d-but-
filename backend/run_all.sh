#!/bin/bash
# ============================================================
# 🚀 Script : run_all.sh (Version finale stable ✅)
# ------------------------------------------------------------
# Exécute le pipeline complet Inpulse-AI Clone :
# 1️⃣ Préparation du dataset (prepare_dataset.py)
# 2️⃣ Entraînement du modèle (train_model.py)
# 3️⃣ Génération des prévisions (predict_sales.py)
# 4️⃣ Rafraîchissement des vues SQL (refresh_views.py)
#
# ➕ Journalisation complète + compatibilité Pytest
# ============================================================

set -euo pipefail  # Stop sur erreur + interdit variables non définies

# === 📁 Détermination des chemins ===
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
BACKEND_DIR="$PROJECT_ROOT/backend"
EXPORT_DIR="$BACKEND_DIR/exports"
LOG_DIR="$BACKEND_DIR/logs"
mkdir -p "$EXPORT_DIR" "$LOG_DIR"

LOGFILE="$LOG_DIR/pipeline_nightly.log"
RUN_TYPE="nightly"
STATUS="FAIL"

# === 🧠 Environnement Python ===
if [ -d "$PROJECT_ROOT/venv" ]; then
    source "$PROJECT_ROOT/venv/bin/activate"
    PYTHON_BIN="venv/bin/python"
else
    echo "⚠️ Aucun venv trouvé, utilisation de python3 global."
    PYTHON_BIN="python3"
fi

export PYTHONPATH="$PROJECT_ROOT"
export PREDICT_INSERT_DB=true

STARTED_AT=$(date -u +"%Y-%m-%dT%H:%M:%S")

{
    echo "============================================================"
    echo "🚀 Lancement du pipeline global (run_all.sh)"
    echo "📂 Projet       : $PROJECT_ROOT"
    echo "🕒 Démarrage    : $STARTED_AT"
    echo "============================================================"

    # Étape 1️⃣ — Préparation du dataset
    echo "📦 Étape 1/4 : Préparation du dataset..."
    $PYTHON_BIN "$BACKEND_DIR/scripts/prepare_dataset.py"

    # Étape 2️⃣ — Entraînement du modèle
    echo "🧠 Étape 2/4 : Entraînement du modèle..."
    $PYTHON_BIN "$BACKEND_DIR/scripts/train_model.py"

    # Étape 3️⃣ — Génération des prévisions
    echo "📈 Étape 3/4 : Génération des prévisions..."
    $PYTHON_BIN "$BACKEND_DIR/scripts/predict_sales.py" --horizon 3

    # Étape 4️⃣ — Rafraîchissement des vues SQL
    echo "📊 Étape 4/4 : Rafraîchissement des vues SQL..."
    if ! $PYTHON_BIN "$BACKEND_DIR/scripts/refresh_views.py"; then
        echo "⚠️ Étape refresh_views ignorée ou non critique."
    fi

    STATUS="OK"
    echo "✅ Pipeline terminé avec succès."

} 2>&1 | tee -a "$LOGFILE"

FINISHED_AT=$(date -u +"%Y-%m-%dT%H:%M:%S")

# === 🗂️ Enregistrement du run dans pipeline_runs ===
echo "🗄️  Enregistrement du run dans la base..." | tee -a "$LOGFILE"
$PYTHON_BIN "$BACKEND_DIR/scripts/log_pipeline.py" \
    "$RUN_TYPE" "$STATUS" "$STARTED_AT" "$FINISHED_AT" "$LOGFILE" >> "$LOGFILE" 2>&1 || true

# === 🔄 Rotation des logs ===
if command -v logrotate >/dev/null 2>&1; then
    logrotate -s "$BACKEND_DIR/logrotate.status" "$BACKEND_DIR/logrotate.conf" || true
fi

# === 🧩 Copie des fichiers exportés pour tests Pytest ===
EXPORT_DST="$PROJECT_ROOT/exports"
mkdir -p "$EXPORT_DST"

latest_dataset=$(ls -t "$EXPORT_DIR"/dataset_sales_*.csv 2>/dev/null | head -n 1 || true)
latest_prediction=$(ls -t "$EXPORT_DIR"/predictions/*.csv 2>/dev/null | head -n 1 || true)
latest_model="$BACKEND_DIR/models/ml/xgb_model_latest.json"

if [ -f "$latest_dataset" ]; then
    cp "$latest_dataset" "$EXPORT_DST"/
    echo "✅ Dataset copié vers $EXPORT_DST/ (Pytest)."
else
    echo "⚠️ Aucun dataset trouvé à copier."
fi

if [ -f "$latest_prediction" ]; then
    cp "$latest_prediction" "$EXPORT_DST"/
    echo "✅ Prédictions copiées vers $EXPORT_DST/ (Pytest)."
fi

if [ -f "$latest_model" ]; then
    cp "$latest_model" "$EXPORT_DST"/
    echo "✅ Modèle XGBoost copié vers $EXPORT_DST/ (Pytest)."
fi

echo "============================================================"
echo "🎯 Pipeline complet terminé — statut final : $STATUS"
echo "📅 Fin : $FINISHED_AT"
echo "============================================================"
echo "🧪 Running internal dashboard integration tests..."
PYTHONPATH=. pytest -q backend/tests/test_internal_dashboard_endpoints.py -s || {
  echo "❌ Tests échoués : arrêt du pipeline"
  exit 1
}
