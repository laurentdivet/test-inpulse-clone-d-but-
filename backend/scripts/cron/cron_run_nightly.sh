#!/usr/bin/env bash
# ============================================================
# 🌙 Script : cron_run_nightly.sh (Inpulse-AI Clone v1.1)
# ------------------------------------------------------------
# 🎯 Exécute le pipeline nightly complet :
#    1️⃣ Récupération météo (OpenWeather)
#    2️⃣ Préparation du dataset complet
#    3️⃣ Entraînement du modèle XGBoost
#    4️⃣ Génération des prévisions
#    5️⃣ Rafraîchissement des vues SQL (dashboards)
#    6️⃣ Notifications Slack / Discord / Email
# ============================================================

set -euo pipefail

# === 🧩 Chemins principaux ===
PROJECT_ROOT="/Users/lolo/code/laurentdivet/dotfiles/nouveauprojet/site/test_inpulse_clone"
BACKEND_DIR="${PROJECT_ROOT}/backend"
LOG_DIR="${BACKEND_DIR}/logs"
SCRIPT_PATH="${BACKEND_DIR}/scripts/run_pipeline.py"
NOTIFY_SCRIPT="${BACKEND_DIR}/scripts/notify_all.sh"
ENV_FILE="${PROJECT_ROOT}/.env"

# === 📁 Création des dossiers nécessaires ===
mkdir -p "${LOG_DIR}"

# === 🕓 Fichiers de log ===
DATE="$(date +"%Y-%m-%d_%H-%M-%S")"
LOG_FILE="${LOG_DIR}/cron_nightly_${DATE}.log"
LATEST_LOG="${LOG_DIR}/cron_nightly_latest.log"

echo "============================================================" | tee -a "${LOG_FILE}"
echo "[$(date '+%Y-%m-%d %H:%M:%S')] 🚀 Lancement du pipeline nightly..." | tee -a "${LOG_FILE}"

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

# === 🌍 Variables d’environnement système ===
export PYTHONPATH="${PROJECT_ROOT}"
export PREDICT_INSERT_DB=true
export TZ="Europe/Paris"
export LANG="fr_FR.UTF-8"
export LC_ALL="fr_FR.UTF-8"

# === 🚀 Exécution du pipeline nightly ===
echo "🌙 [$(date '+%Y-%m-%d %H:%M:%S')] Démarrage du pipeline nightly..." | tee -a "${LOG_FILE}"
PYTHONPATH=. python3 "${SCRIPT_PATH}" --type nightly --triggered_by cron 2>&1 | tee -a "${LOG_FILE}"
EXIT_CODE=${PIPESTATUS[0]}

# === 📊 Résumé d’exécution ===
if [ ${EXIT_CODE} -eq 0 ]; then
  echo "✅ Pipeline nightly terminé avec succès à $(date '+%H:%M:%S')" | tee -a "${LOG_FILE}"
  if [ -x "${NOTIFY_SCRIPT}" ]; then
    "${NOTIFY_SCRIPT}" success "✅ Pipeline nightly terminé avec succès" \
      "Exécution complète du pipeline Inpulse-AI Clone sans erreur.\n🕒 $(date '+%Y-%m-%d %H:%M:%S')"
  fi
else
  echo "❌ Erreur durant le pipeline nightly (code ${EXIT_CODE}) à $(date '+%H:%M:%S')" | tee -a "${LOG_FILE}"
  if [ -x "${NOTIFY_SCRIPT}" ]; then
    "${NOTIFY_SCRIPT}" error "❌ Pipeline nightly — Échec d’exécution" \
      "Code erreur ${EXIT_CODE}. Consulte le log complet : backend/logs/cron_nightly_${DATE}.log"
  fi
fi

# === 🧹 Rotation & gestion des logs ===
cp "${LOG_FILE}" "${LATEST_LOG}" 2>/dev/null || true
find "${LOG_DIR}" -type f -name "cron_nightly_*.log" -mtime +14 -delete || true
echo "🧹 Rotation des logs terminée." | tee -a "${LOG_FILE}"

# === 🏁 Résumé final ===
if [ ${EXIT_CODE} -eq 0 ]; then
  echo "🏁 Fin du job nightly avec succès : $(date '+%Y-%m-%d %H:%M:%S')" | tee -a "${LOG_FILE}"
else
  echo "🏁 Fin du job nightly avec erreurs : $(date '+%Y-%m-%d %H:%M:%S')" | tee -a "${LOG_FILE}"
fi
echo "============================================================" | tee -a "${LOG_FILE}"

exit ${EXIT_CODE}
