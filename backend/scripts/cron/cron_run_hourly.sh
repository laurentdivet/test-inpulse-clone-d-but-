#!/usr/bin/env bash
# ============================================================
# ⏰ Script : cron_run_hourly.sh  (Inpulse-AI Clone v1.0)
# ------------------------------------------------------------
# 🎯 Exécute le pipeline horaire ultra-léger :
#    - Recharge les ventes récentes (<24h)
#    - Met à jour les prévisions à court terme
#    - Gère les logs + rotation automatique
# ============================================================

set -euo pipefail

# === 🧩 Chemins principaux ===
PROJECT_ROOT="/Users/lolo/code/laurentdivet/dotfiles/nouveauprojet/site/test_inpulse_clone"
BACKEND_DIR="${PROJECT_ROOT}/backend"
LOG_DIR="${BACKEND_DIR}/logs"
SCRIPT_PATH="${BACKEND_DIR}/scripts/run_pipeline.py"
ENV_FILE="${PROJECT_ROOT}/.env"

# === 📁 Création des dossiers nécessaires ===
mkdir -p "${LOG_DIR}"

# === 🕓 Fichiers de log ===
DATE="$(date +"%Y-%m-%d_%H-%M-%S")"
LOG_FILE="${LOG_DIR}/pipeline_hourly_${DATE}.log"
LATEST_LOG="${LOG_DIR}/pipeline_hourly_latest.log"

# === 🔐 Chargement du fichier .env ===
if [ -f "${ENV_FILE}" ]; then
  echo "🔎 Chargement des variables d’environnement depuis ${ENV_FILE}" | tee -a "${LOG_FILE}"
  set -a
  source "${ENV_FILE}"
  set +a
else
  echo "⚠️ Aucun fichier .env trouvé à la racine du projet (${ENV_FILE})" | tee -a "${LOG_FILE}"
fi

# === 🧠 Activation du venv (si présent) ===
if [ -d "${PROJECT_ROOT}/venv" ]; then
  source "${PROJECT_ROOT}/venv/bin/activate"
  echo "✅ Environnement virtuel activé." | tee -a "${LOG_FILE}"
else
  echo "⚠️ Aucun environnement virtuel détecté, exécution sans venv..." | tee -a "${LOG_FILE}"
fi

# === 🌍 Variables d'environnement ===
export PYTHONPATH="${PROJECT_ROOT}"
export PREDICT_INSERT_DB=true
export TZ="Europe/Paris"
export LANG="fr_FR.UTF-8"
export LC_ALL="fr_FR.UTF-8"

# === 🚀 Exécution du pipeline horaire ===
echo "🚀 [$(date '+%Y-%m-%d %H:%M:%S')] Lancement du pipeline horaire..." | tee -a "${LOG_FILE}"

python3 "${SCRIPT_PATH}" --type hourly --triggered_by cron 2>&1 | tee -a "${LOG_FILE}"
EXIT_CODE=${PIPESTATUS[0]}

# === 📊 Résumé d’exécution ===
if [ ${EXIT_CODE} -eq 0 ]; then
  echo "✅ Pipeline horaire terminé avec succès à $(date '+%H:%M:%S')" | tee -a "${LOG_FILE}"
else
  echo "❌ Erreur durant le pipeline horaire (code ${EXIT_CODE}) à $(date '+%H:%M:%S')" | tee -a "${LOG_FILE}"
fi

# === 🧹 Rotation des logs ===
cp "${LOG_FILE}" "${LATEST_LOG}" 2>/dev/null || true
find "${LOG_DIR}" -type f -name "pipeline_hourly_*.log" -mtime +7 -delete || true
echo "🧹 Rotation des logs terminée." | tee -a "${LOG_FILE}"
echo "📁 Logs disponibles dans : ${LOG_DIR}" | tee -a "${LOG_FILE}"
# === Health check routes (API structure)
bash backend/scripts/check_routes_health.sh >> backend/logs/cron_routes_health.log 2>&1
# === Génération du rapport de supervision du pipeline ===
PYTHONPATH="$BASE_DIR" python3 "$BASE_DIR/backend/scripts/monitor_pipeline_status.py" >> "$BASE_DIR/backend/logs/monitoring.log" 2>&1

# === 🏁 Résumé final ===
echo "🏁 Fin du job horaire : $(date '+%Y-%m-%d %H:%M:%S')" | tee -a "${LOG_FILE}"
exit ${EXIT_CODE}
