#!/bin/bash
# ============================================================
# 🚀 Script : run_incremental.sh (Inpulse-AI Clone)
# ------------------------------------------------------------
# Exécute la version rapide du pipeline :
# 1️⃣ Prépare le dataset (prepare_dataset.py)
# 2️⃣ Génère les prévisions (predict_sales.py)
#
# Compatible avec Pytest, Cron et exécution manuelle.
# ============================================================

set -euo pipefail  # stop sur erreur + variables non définies = erreur

# === Détermination dynamique des chemins ===
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Si on est déjà dans backend/
if [[ "$(basename "$SCRIPT_DIR")" == "backend" ]]; then
    PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
    BACKEND_DIR="$SCRIPT_DIR"
# Si on est à la racine du projet
elif [ -d "$SCRIPT_DIR/backend" ]; then
    PROJECT_ROOT="$SCRIPT_DIR"
    BACKEND_DIR="$SCRIPT_DIR/backend"
else
    echo "❌ Impossible de déterminer le répertoire backend."
    exit 1
fi

# === Dossiers importants ===
SCRIPTS_DIR="$BACKEND_DIR/scripts"
EXPORT_DIR="$BACKEND_DIR/exports"
LOG_DIR="$BACKEND_DIR/logs"
LOG_SCRIPT="$SCRIPTS_DIR/log_pipeline.py"

mkdir -p "$EXPORT_DIR" "$LOG_DIR"

LOGFILE="$LOG_DIR/pipeline_hourly.log"
RUN_TYPE="hourly"

# === Activation de l’environnement virtuel ===
if [ -d "$PROJECT_ROOT/venv" ]; then
    # shellcheck source=/dev/null
    source "$PROJECT_ROOT/venv/bin/activate"
    PYBIN="python"
else
    echo "⚠️ Aucun environnement virtuel trouvé, exécution avec python3 système."
    PYBIN="python3"
fi

# === Variables d’environnement ===
export PYTHONPATH="$PROJECT_ROOT"
export PREDICT_INSERT_DB="true"

STARTED_AT="$(date -u +"%Y-%m-%dT%H:%M:%S")"
STATUS="failed"  # par défaut

log() { echo -e "$*" | tee -a "$LOGFILE"; }

run_step() {
    local title="$1"; shift
    log "------------------------------------------------------------"
    log "▶️  $title"
    if "$@" >>"$LOGFILE" 2>&1; then
        log "✅ $title : OK"
    else
        log "❌ $title : échec"
        log "------ 🔍 Détails de l’erreur ------"
        tail -n 30 "$LOGFILE" || true
        log "-----------------------------------"
        if [ -f "$LOG_SCRIPT" ]; then
            "$PYBIN" "$LOG_SCRIPT" "$RUN_TYPE" "failed" \
                "$STARTED_AT" "$(date -u +"%Y-%m-%dT%H:%M:%S")" "$LOGFILE" || true
        fi
        exit 1
    fi
}

# === En-tête exécution ===
log "============================================================"
log "🚀 Lancement du pipeline incrémental (run_incremental.sh)"
log "📁 Projet       : $PROJECT_ROOT"
log "🕒 Démarrage    : $STARTED_AT"
log "============================================================"

# ============================================================
# 1️⃣ Préparation du dataset
# ============================================================
run_step "Étape 1/2 : Préparation du dataset" \
    "$PYBIN" "$SCRIPTS_DIR/prepare_dataset.py"

# ============================================================
# 2️⃣ Génération des prévisions
# ============================================================
run_step "Étape 2/2 : Génération des prévisions (rapide)" \
    "$PYBIN" "$SCRIPTS_DIR/predict_sales.py" --horizon 3

STATUS="success"
FINISHED_AT="$(date -u +"%Y-%m-%dT%H:%M:%S")"

log "============================================================"
log "🎉 Pipeline incrémental terminé avec succès."
log "📅 Fin : $FINISHED_AT"
log "============================================================"

# ============================================================
# 3️⃣ Enregistrement du run en base
# ============================================================
if [ -f "$LOG_SCRIPT" ]; then
    log "🗂️  Enregistrement du run dans pipeline_runs..."
    "$PYBIN" "$LOG_SCRIPT" "$RUN_TYPE" "$STATUS" \
        "$STARTED_AT" "$FINISHED_AT" "$LOGFILE" || true
else
    log "❌ Script log_pipeline.py introuvable : $LOG_SCRIPT"
    exit 1
fi

# ============================================================
# 4️⃣ Rotation des logs (optionnelle)
# ============================================================
if command -v logrotate >/dev/null 2>&1; then
    log "🌀 Rotation des logs…"
    logrotate -s "$BACKEND_DIR/logrotate.status" \
              "$BACKEND_DIR/logrotate.conf" || true
fi

# ============================================================
# 5️⃣ Copie des artefacts pour compatibilité Pytest
# ============================================================
EXPORT_DST="$PROJECT_ROOT/exports"
mkdir -p "$EXPORT_DST"

# Copie du dataset le plus récent
latest_dataset="$(ls -t "$EXPORT_DIR"/dataset_sales_*.csv 2>/dev/null | head -n 1 || true)"
if [ -f "$latest_dataset" ]; then
    cp -f "$latest_dataset" "$EXPORT_DST"/
    log "📄 Dataset copié vers $EXPORT_DST/ pour Pytest."
else
    log "⚠️ Aucun dataset trouvé à copier."
fi

# Copie du dataset alias
if [ -f "$EXPORT_DIR/dataset_sales_latest.csv" ]; then
    cp -f "$EXPORT_DIR/dataset_sales_latest.csv" "$EXPORT_DST"/ || true
fi

# Copie des dernières prédictions si présentes
if ls "$EXPORT_DIR"/predictions/predictions_*.csv >/dev/null 2>&1; then
    cp -f "$EXPORT_DIR"/predictions/predictions_*.csv "$EXPORT_DST"/ || true
    log "📈 Prédictions copiées vers $EXPORT_DST/."
fi

log "🎯 Exécution incrémentale terminée."
exit 0
