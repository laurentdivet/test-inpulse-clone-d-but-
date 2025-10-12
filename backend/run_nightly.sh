#!/usr/bin/env bash
# ============================================================
# 💤 Script : run_nightly.sh  (Inpulse-AI Clone v1.0)
# ------------------------------------------------------------
# 🎯 Exécute le pipeline nightly complet chaque nuit :
#    - Active le venv
#    - Définit le PYTHONPATH
#    - Lance run_pipeline.py
#    - Gère les logs + notifications automatiques
# ============================================================

set -euo pipefail

# === Configuration des chemins ===
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BACKEND_DIR="${PROJECT_ROOT}/backend"
LOG_DIR="${BACKEND_DIR}/logs"
EXPORT_DIR="${BACKEND_DIR}/exports"
ENV_FILE="${PROJECT_ROOT}/.env"

# === Fichiers de log ===
DATE="$(date +"%Y-%m-%d_%H-%M-%S")"
LOG_FILE="${LOG_DIR}/pipeline_nightly_${DATE}.log"
LATEST_LOG="${LOG_DIR}/pipeline_nightly_latest.log"

# === Création des dossiers nécessaires ===
mkdir -p "${LOG_DIR}" "${EXPORT_DIR}"

# === Chargement du fichier .env ===
if [ -f "${ENV_FILE}" ]; then
  set -a; source "${ENV_FILE}"; set +a
  echo "🔎 .env chargé depuis ${ENV_FILE}" | tee -a "${LOG_FILE}"
fi

# === Activation du venv ===
if [ -d "${PROJECT_ROOT}/venv" ]; then
  source "${PROJECT_ROOT}/venv/bin/activate"
  echo "✅ Environnement virtuel activé." | tee -a "${LOG_FILE}"
fi

# === Variables globales ===
export PYTHONPATH="${PROJECT_ROOT}"
export PREDICT_INSERT_DB=true
export TZ="Europe/Paris"

# === Lancement du pipeline ===
echo "🚀 [$(date +"%Y-%m-%d %H:%M:%S")] Démarrage du pipeline nightly..." | tee -a "${LOG_FILE}"
python3 "${BACKEND_DIR}/scripts/run_pipeline.py" --type nightly --triggered_by cron 2>&1 | tee -a "${LOG_FILE}"
EXIT_CODE=${PIPESTATUS[0]}

# === Notifications ===
if [ ${EXIT_CODE} -eq 0 ]; then
  echo "✅ Pipeline nightly terminé avec succès." | tee -a "${LOG_FILE}"
  PYTHONPATH=. backend/scripts/notify_all.sh success "Pipeline nightly terminé avec succès 🎯" "Inpulse-AI Clone"
else
  echo "❌ Erreur durant le pipeline nightly (code ${EXIT_CODE})" | tee -a "${LOG_FILE}"
  PYTHONPATH=. backend/scripts/notify_all.sh error "Échec du pipeline nightly ❌ (code ${EXIT_CODE})" "Inpulse-AI Clone"
fi

# === Rotation logs ===
cp "${LOG_FILE}" "${LATEST_LOG}" 2>/dev/null || true
find "${LOG_DIR}" -type f -name "pipeline_nightly_*.log" -mtime +7 -delete || true
echo "🧹 Rotation des logs terminée." | tee -a "${LOG_FILE}"
