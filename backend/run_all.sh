#!/bin/bash
# ============================================================
# 🚀 Script global d'orchestration - Inpulse-AI Clone
# Exécute toutes les étapes du pipeline et enregistre un log en base.
# Compatible tests Pytest, cronjobs, ou exécution manuelle.
# ============================================================

set -euo pipefail  # stop si erreur + variables non définies = erreur

# --- Déterminer la racine du projet ---
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$SCRIPT_DIR"

# --- Activer l’environnement virtuel ---
if [ -d "$PROJECT_ROOT/venv" ]; then
    source "$PROJECT_ROOT/venv/bin/activate"
else
    echo "❌ Environnement virtuel non trouvé à $PROJECT_ROOT/venv"
    exit 1
fi

# --- Créer dossier logs si inexistant ---
mkdir -p "$SCRIPT_DIR/logs"
LOGFILE="$SCRIPT_DIR/logs/pipeline_nightly.log"

RUN_TYPE="nightly"
STARTED_AT=$(date -u +"%Y-%m-%dT%H:%M:%S")
STATUS="FAIL"  # défaut → FAIL, sera mis à OK si tout passe

{
    echo "🚀 Lancement du pipeline global..."

    # 1️⃣ Rafraîchir les vues SQL
    echo "🔄 Rafraîchissement des vues..."
    python "$SCRIPT_DIR/scripts/refresh_views.py"

    # 2️⃣ Préparer le dataset
    echo "📊 Préparation des données..."
    python "$SCRIPT_DIR/scripts/prepare_data.py"

    # 3️⃣ Lancer la prévision
    echo "📈 Génération des prévisions..."
    python "$SCRIPT_DIR/scripts/run_forecast.py"

    # 4️⃣ Mettre à jour les dashboards (vues)
    echo "🔄 Mise à jour des vues dashboard..."
    python "$SCRIPT_DIR/scripts/refresh_views.py"

    echo "✅ Pipeline terminé avec succès."
    STATUS="OK"

} 2>&1 | tee -a "$LOGFILE"

FINISHED_AT=$(date -u +"%Y-%m-%dT%H:%M:%S")

# 5️⃣ Log du run en base
python "$SCRIPT_DIR/scripts/log_pipeline.py" \
    "$RUN_TYPE" "$STATUS" "$STARTED_AT" "$FINISHED_AT" "$LOGFILE"

# 6️⃣ Rotation des logs (si logrotate dispo)
if command -v logrotate >/dev/null 2>&1; then
    logrotate -s "$SCRIPT_DIR/logrotate.status" "$SCRIPT_DIR/logrotate.conf" || true
fi
