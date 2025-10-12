#!/usr/bin/env bash
# ============================================================
# ⚙️ Script : install_cron_jobs.sh
# ------------------------------------------------------------
# Installe toutes les tâches CRON du projet Inpulse-AI Clone :
#   1️⃣ Healthcheck DB (3:00)
#   2️⃣ Hourly pipeline (chaque heure)
#   3️⃣ Incremental pipeline (toutes les 6 h)
#   4️⃣ Nightly pipeline (3:15)
#   5️⃣ Cron Health Monitor (chaque heure à H+50)
#
# Options :
#   --dry-run   ➜ affiche ce qui serait fait sans rien modifier
# ============================================================

set -euo pipefail

# === Paramètres principaux ===
PROJECT_ROOT="/Users/lolo/code/laurentdivet/dotfiles/nouveauprojet/site/test_inpulse_clone"
BACKEND_DIR="${PROJECT_ROOT}/backend"
CRON_DIR="${BACKEND_DIR}/scripts/cron"
LOG_DIR="${BACKEND_DIR}/logs"
VENV_PATH="${PROJECT_ROOT}/venv/bin/activate"
DRY_RUN=false

# === Gestion des arguments ===
if [[ "${1:-}" == "--dry-run" ]]; then
  DRY_RUN=true
  echo "🧪 Mode simulation activé (--dry-run)"
fi

# === Vérification du venv ===
echo "🔍 Vérification de l’environnement virtuel..."
if [ ! -f "${VENV_PATH}" ]; then
  echo "❌ Environnement virtuel introuvable à : ${VENV_PATH}"
  echo "💡 Crée-le avec : python3 -m venv venv && source venv/bin/activate"
  exit 1
else
  echo "✅ Environnement virtuel détecté."
fi

# === Vérification des scripts ===
REQUIRED_FILES=(
  "${CRON_DIR}/cron_db_healthcheck.sh"
  "${CRON_DIR}/cron_run_hourly.sh"
  "${CRON_DIR}/cron_run_incremental.sh"
  "${CRON_DIR}/cron_run_nightly.sh"
  "${CRON_DIR}/cron_check_health.sh"
)

echo "🔍 Vérification des scripts cron..."
for f in "${REQUIRED_FILES[@]}"; do
  if [ ! -f "$f" ]; then
    echo "❌ Script manquant : $f"
    exit 1
  fi
done
echo "✅ Tous les scripts cron nécessaires sont présents."

# === Création du dossier logs ===
if [ ! -d "${LOG_DIR}" ]; then
  if [ "$DRY_RUN" = false ]; then
    mkdir -p "${LOG_DIR}"
  fi
  echo "📁 Dossier de logs créé : ${LOG_DIR}"
else
  echo "📂 Dossier de logs déjà présent."
fi

# === Sauvegarde de la crontab actuelle ===
BACKUP_FILE="${LOG_DIR}/crontab_backup_$(date +'%Y%m%d_%H%M%S').txt"
if [ "$DRY_RUN" = false ]; then
  crontab -l > "${BACKUP_FILE}" 2>/dev/null || true
fi
echo "💾 Crontab actuelle sauvegardée : ${BACKUP_FILE}"

# === Définition du contenu à installer ===
CRON_CONTENT=$(cat <<EOF
# ============================================================
# 🕓 Inpulse-AI Clone — CRON JOBS
# Installé le $(date '+%Y-%m-%d %H:%M:%S')
# ============================================================

# 1️⃣ Healthcheck DB — chaque nuit à 3h00
0 3 * * * /opt/miniconda3/bin/bash ${CRON_DIR}/cron_db_healthcheck.sh >> ${LOG_DIR}/cron_health.log 2>&1

# 2️⃣ Hourly — toutes les heures
0 * * * * /opt/miniconda3/bin/bash ${CRON_DIR}/cron_run_hourly.sh >> ${LOG_DIR}/cron_hourly.log 2>&1

# 3️⃣ Incremental — toutes les 6 heures
0 */6 * * * /opt/miniconda3/bin/bash ${CRON_DIR}/cron_run_incremental.sh >> ${LOG_DIR}/cron_incremental.log 2>&1

# 4️⃣ Nightly — chaque nuit à 3h15
15 3 * * * /opt/miniconda3/bin/bash ${CRON_DIR}/cron_run_nightly.sh >> ${LOG_DIR}/cron_nightly.log 2>&1

# 5️⃣ Cron Health Monitor — chaque heure à H+50
50 * * * * /opt/miniconda3/bin/bash ${CRON_DIR}/cron_check_health.sh >> ${LOG_DIR}/cron_health.log 2>&1
EOF
)

# === Installation ou simulation ===
if [ "$DRY_RUN" = true ]; then
  echo ""
  echo "🧩 Mode --dry-run : aucun changement effectué."
  echo "Voici la crontab qui serait installée :"
  echo "------------------------------------------------------------"
  echo "${CRON_CONTENT}"
  echo "------------------------------------------------------------"
else
  (
    crontab -l 2>/dev/null || true
    echo "${CRON_CONTENT}"
  ) | crontab -
  echo "✅ Nouvelle crontab installée avec succès."
fi

# === Résumé final ===
echo "🏁 Installation terminée."
echo "💡 Pour vérifier : crontab -l"
echo "💡 Logs : ${LOG_DIR}"
