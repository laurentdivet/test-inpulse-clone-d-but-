#!/usr/bin/env bash
# ============================================================
# 💤 Script : run_nightly.sh  (Inpulse-AI Clone v1.0)
# ------------------------------------------------------------
# 🎯 Exécute le pipeline nightly complet chaque nuit :
#    - Active le venv
#    - Définit le PYTHONPATH
#    - Lance run_pipeline.py avec les bons arguments
#    - Gère les logs et rotation automatique
# ============================================================

# === Configuration des chemins ===
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BACKEND_DIR="${PROJECT_ROOT}/backend"
LOG_DIR="${BACKEND_DIR}/logs"
EXPORT_DIR="${BACKEND_DIR}/exports"

# === Fichiers de log ===
DATE=$(date +"%Y-%m-%d_%H-%M-%S")
LOG_FILE="${LOG_DIR}/pipeline_nightly_${DATE}.log"
LATEST_LOG="${LOG_DIR}/pipeline_nightly_latest.log"

# === Activation de l'environnement virtuel ===
if [ -d "${PROJECT_ROOT}/venv" ]; then
  source "${PROJECT_ROOT}/venv/bin/activate"
  echo "✅ Environnement virtuel activé."
else
  echo "⚠️ Aucun venv détecté, tentative sans virtualenv..."
fi

# === Variables d'environnement ===
export PYTHONPATH="${PROJECT_ROOT}"
export PREDICT_INSERT_DB=true
export TZ="Europe/Paris"
export LANG="fr_FR.UTF-8"
export LC_ALL="fr_FR.UTF-8"

# === Vérification des dossiers ===
mkdir -p "${LOG_DIR}" "${EXPORT_DIR}"

# === Lancement du pipeline ===
echo "🚀 [$(date +"%Y-%m-%d %H:%M:%S")] Démarrage du pipeline nightly..." | tee -a "${LOG_FILE}"

python3 "${BACKEND_DIR}/scripts/run_pipeline.py" \
    --type nightly \
    --triggered_by cron \
    2>&1 | tee -a "${LOG_FILE}"

EXIT_CODE=${PIPESTATUS[0]}

# === Résumé et rotation ===
if [ $EXIT_CODE -eq 0 ]; then
    echo "✅ Pipeline nightly terminé avec succès à $(date +"%H:%M:%S")" | tee -a "${LOG_FILE}"
else
    echo "❌ Erreur durant le pipeline nightly (code ${EXIT_CODE}) à $(date +"%H:%M:%S")" | tee -a "${LOG_FILE}"
fi

# Met à jour le dernier log
cp "${LOG_FILE}" "${LATEST_LOG}"

# Rotation : conserve les 7 derniers logs
find "${LOG_DIR}" -name "pipeline_nightly_*.log" -type f -mtime +7 -delete

echo "🧹 Rotation des logs terminée."
echo "📁 Logs disponibles dans : ${LOG_DIR}"
