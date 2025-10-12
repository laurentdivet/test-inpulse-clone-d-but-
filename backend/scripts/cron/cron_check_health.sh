#!/usr/bin/env bash
# ============================================================
# 🩺 Inpulse-AI Clone — Cron Healthcheck
# ------------------------------------------------------------
# Vérifie que les pipelines cron (hourly, incremental, nightly)
# ont bien tourné récemment :
#  - Vérifie la présence de logs récents (< 2h, < 8h, < 24h)
#  - Envoie une alerte Slack/Email si un job est manquant
# ============================================================

set -euo pipefail

# === Variables principales ===
PROJECT_ROOT="/Users/lolo/code/laurentdivet/dotfiles/nouveauprojet/site/test_inpulse_clone"
BACKEND_DIR="${PROJECT_ROOT}/backend"
LOG_DIR="${BACKEND_DIR}/logs"
ENV_FILE="${PROJECT_ROOT}/.env"
NOTIFY_SCRIPT="${BACKEND_DIR}/scripts/notify_all.sh"

# === Charger les variables d’environnement (.env) ===
if [ -f "${ENV_FILE}" ]; then
  set -a
  source "${ENV_FILE}"
  set +a
else
  echo "⚠️ Aucun fichier .env trouvé à ${ENV_FILE} — Slack et email non configurés."
fi

# === Configuration des délais max (heures) ===
MAX_HOURLY=2
MAX_INCREMENTAL=8
MAX_NIGHTLY=26  # marge 2h

# === Détection OS pour 'stat' (macOS vs Linux) ===
get_mtime() {
  if stat --version >/dev/null 2>&1; then
    # Linux (GNU coreutils)
    stat -c "%Y" "$1"
  else
    # macOS (BSD stat)
    stat -f "%m" "$1"
  fi
}

# === Fonction de vérification d’un job ===
check_last_run() {
  local log_prefix="$1"
  local max_age_hours="$2"

  local last_file
  last_file=$(find "${LOG_DIR}" -type f -name "${log_prefix}_*.log" -printf "%T@ %p\n" 2>/dev/null | sort -nr | head -1 | awk '{print $2}')

  if [ -z "$last_file" ]; then
    echo "❌ Aucun log trouvé pour ${log_prefix}"
    return 1
  fi

  local last_mod
  last_mod=$(get_mtime "$last_file")
  local now
  now=$(date +%s)
  local diff=$(( (now - last_mod) / 3600 ))

  if [ "$diff" -gt "$max_age_hours" ]; then
    echo "⚠️ ${log_prefix} trop ancien : ${diff}h (> ${max_age_hours}h)"
    return 1
  fi

  echo "✅ ${log_prefix} OK (${diff}h depuis la dernière exécution)"
  return 0
}

# === Vérifications principales ===
echo "🔎 Vérification de l’état des jobs CRON..."
STATUS=0

check_last_run "pipeline_hourly" "$MAX_HOURLY" || STATUS=1
check_last_run "cron_incremental" "$MAX_INCREMENTAL" || STATUS=1
check_last_run "cron_nightly" "$MAX_NIGHTLY" || STATUS=1

# === Envoi d’alerte Slack ou Email ===
send_alert() {
  local message="$1"
  local title="$2"

  # 1️⃣ Slack Webhook si dispo
  if [ -n "${SLACK_WEBHOOK_URL:-}" ]; then
    curl -s -X POST -H 'Content-type: application/json' \
      --data "{\"text\":\":warning: *${title}* — ${message}\"}" \
      "${SLACK_WEBHOOK_URL}" >/dev/null 2>&1 && echo "📨 Alerte Slack envoyée."
    return
  fi

  # 2️⃣ Sinon fallback via notify_all.sh
  if [ -x "${NOTIFY_SCRIPT}" ]; then
    PYTHONPATH=. "${NOTIFY_SCRIPT}" error "${title}" "${message}" || true
  else
    echo "⚠️ Aucun canal d’alerte disponible (Slack/notify_all.sh manquant)."
  fi
}

# === Résumé et actions ===
if [ "$STATUS" -ne 0 ]; then
  echo "❌ Des anomalies ont été détectées dans les jobs CRON."
  send_alert "Un ou plusieurs jobs CRON n’ont pas tourné dans les délais !" \
             "⚠️ Anomalie Cron Inpulse-AI Clone"
else
  echo "✅ Tous les jobs CRON sont en bonne santé."
fi

echo "🏁 Vérification terminée à $(date '+%Y-%m-%d %H:%M:%S')."
