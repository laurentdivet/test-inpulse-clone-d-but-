#!/usr/bin/env bash
# ============================================================
# 🩺 CRON : Vérification et nettoyage du schéma DB (Inpulse-AI Clone)
# ------------------------------------------------------------
# Exécuté chaque nuit à 3h00 pour :
#   ✅ Nettoyer le schéma strictement (run_cleanup_strict.py)
#   ✅ Valider la cohérence ORM ↔ MySQL
#   ✅ Journaliser les résultats
#   ✅ Envoyer une notification (succès / erreur / avertissement)
# ============================================================

set -euo pipefail

PROJECT_ROOT="/Users/lolo/code/laurentdivet/dotfiles/nouveauprojet/site/test_inpulse_clone"
BACKEND_DIR="${PROJECT_ROOT}/backend"
LOG_DIR="${BACKEND_DIR}/logs"
ENV_FILE="${PROJECT_ROOT}/.env"
NOTIFY_SCRIPT="${BACKEND_DIR}/scripts/notify_all.sh"

mkdir -p "${LOG_DIR}"

DATE="$(date '+%Y-%m-%d_%H-%M-%S')"
LOG_FILE="${LOG_DIR}/cron_health_${DATE}.log"
LATEST_LOG="${LOG_DIR}/cron_health_latest.log"

echo "============================================================" | tee -a "${LOG_FILE}"
echo "[$(date '+%Y-%m-%d %H:%M:%S')] 🩺 Démarrage du Healthcheck DB..." | tee -a "${LOG_FILE}"

# === Charger les variables d’environnement ===
if [ -f "${ENV_FILE}" ]; then
  echo "🔎 Chargement des variables d’environnement depuis ${ENV_FILE}" | tee -a "${LOG_FILE}"
  set -a
  source "${ENV_FILE}"
  set +a
else
  echo "⚠️ Aucun fichier .env trouvé à la racine du projet." | tee -a "${LOG_FILE}"
fi

# === Étape 1 : Nettoyage strict du schéma ===
echo "🧹 Étape 1 : Nettoyage strict du schéma..." | tee -a "${LOG_FILE}"
if PYTHONPATH=. python3 "${BACKEND_DIR}/scripts/run_cleanup_strict.py" >> "${LOG_FILE}" 2>&1; then
  echo "✅ Nettoyage strict terminé avec succès." | tee -a "${LOG_FILE}"
else
  echo "❌ Erreur durant le nettoyage strict du schéma." | tee -a "${LOG_FILE}"
  [ -x "${NOTIFY_SCRIPT}" ] && "${NOTIFY_SCRIPT}" error "❌ Healthcheck DB — Échec du nettoyage strict"
  exit 1
fi

# === Étape 2 : Validation du schéma ORM ↔ DB ===
echo "🧠 Étape 2 : Validation stricte du schéma ORM ↔ DB..." | tee -a "${LOG_FILE}"
if PYTHONPATH=. python3 "${BACKEND_DIR}/scripts/validate_schema.py" --export-json --strict >> "${LOG_FILE}" 2>&1; then
  echo "✅ Validation du schéma réussie." | tee -a "${LOG_FILE}"
else
  echo "⚠️ Divergences détectées entre ORM et schéma MySQL." | tee -a "${LOG_FILE}"
  [ -x "${NOTIFY_SCRIPT}" ] && "${NOTIFY_SCRIPT}" warning "⚠️ Healthcheck DB — Divergences ORM↔MySQL détectées"
  exit 2
fi

# === Résumé final ===
echo "🏁 Healthcheck DB terminé à $(date '+%Y-%m-%d %H:%M:%S')" | tee -a "${LOG_FILE}"
echo "------------------------------------------------------------" | tee -a "${LOG_FILE}"

# === Log le plus récent ===
cp "${LOG_FILE}" "${LATEST_LOG}" 2>/dev/null || true

# === Rotation des logs (>14 jours) ===
find "${LOG_DIR}" -type f -name "cron_health_*.log" -mtime +14 -delete || true
echo "🧹 Rotation des logs terminée." | tee -a "${LOG_FILE}"

# === Notification de succès ===
if [ -x "${NOTIFY_SCRIPT}" ]; then
  "${NOTIFY_SCRIPT}" success "✅ Healthcheck DB terminé sans anomalies" "Tout est conforme dans la base Inpulse-AI Clone"
fi

echo "🎯 Fin du job Healthcheck DB à $(date '+%Y-%m-%d %H:%M:%S')" | tee -a "${LOG_FILE}"
echo "============================================================" | tee -a "${LOG_FILE}"
