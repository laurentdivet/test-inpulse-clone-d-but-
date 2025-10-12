#!/usr/bin/env bash
# ==========================================================
# 🩺 Script : check_cron_health.sh
# ----------------------------------------------------------
# Vérifie l’état des jobs CRON (nightly, incrémental, refresh)
# et envoie :
#   - un rapport complet par mail
#   - une alerte Slack/Discord en cas d’échec
# ==========================================================

set -euo pipefail

# === Configuration des chemins ===
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
LOG_DIR="${PROJECT_ROOT}/backend/logs"
REPORT_DIR="${LOG_DIR}/reports"
DATE_YESTERDAY=$(date -v-1d +"%Y-%m-%d" 2>/dev/null || date -d "yesterday" +"%Y-%m-%d")
DATE_TODAY=$(date +"%Y-%m-%d")

mkdir -p "${REPORT_DIR}"
REPORT_FILE="${REPORT_DIR}/cron_health_${DATE_TODAY}.txt"

# === Configuration alertes ===
ADMIN_EMAIL="laurentdivet@icloud.com"
MAIL_SUBJECT="📊 Rapport Cron Inpulse-AI Clone — ${DATE_TODAY}"

# URL du webhook (Slack **ou** Discord)
# 👉 à personnaliser selon ton environnement
WEBHOOK_URL="https://hooks.slack.com/services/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"
# ou pour Discord :
# WEBHOOK_URL="https://discord.com/api/webhooks/TON_ID/TON_TOKEN"

# === En-tête du rapport ===
{
  echo "============================================================"
  echo "🧠 Rapport de santé CRON — Inpulse-AI Clone"
  echo "📅 Date : ${DATE_TODAY}"
  echo "============================================================"
  echo ""
} > "${REPORT_FILE}"

# === Fonction d’analyse ===
analyze_log() {
  local pattern="$1"
  local title="$2"
  local log_file
  log_file=$(find "${LOG_DIR}" -name "${pattern}_${DATE_YESTERDAY}.log" -o -name "${pattern}_${DATE_TODAY}.log" | tail -n 1)

  echo "📘 ${title}" >> "${REPORT_FILE}"
  echo "────────────────────────────────────────────────────────────" >> "${REPORT_FILE}"

  if [ -z "${log_file}" ]; then
    echo "⚠️  Aucun log trouvé pour ${title}" >> "${REPORT_FILE}"
    echo "" >> "${REPORT_FILE}"
    return
  fi

  if grep -q "❌" "${log_file}"; then
    echo "❌ Erreur détectée dans le log :" >> "${REPORT_FILE}"
    tail -n 5 "${log_file}" >> "${REPORT_FILE}"
  elif grep -q "✅" "${log_file}"; then
    echo "✅ Exécution réussie" >> "${REPORT_FILE}"
    grep "✅" "${log_file}" | tail -n 2 >> "${REPORT_FILE}"
  else
    echo "⚠️  Aucune trace explicite de succès ou d’échec dans ${log_file}" >> "${REPORT_FILE}"
  fi

  echo "" >> "${REPORT_FILE}"
}

# === Analyse des jobs ===
analyze_log "cron_refresh" "Rafraîchissement des vues SQL (04h00)"
analyze_log "cron_nightly" "Pipeline complet Nightly (06h00)"
analyze_log "cron_incremental" "Pipeline Incrémental (07h00–22h00)"
analyze_log "cron_hourly" "Pipeline Léger (08h00–21h30)"

# === Synthèse globale ===
{
  echo "============================================================"
  echo "📊 Synthèse globale"
  echo "============================================================"
  TOTAL_OK=$(grep -c "✅" "${REPORT_FILE}" || true)
  TOTAL_ERR=$(grep -c "❌" "${REPORT_FILE}" || true)
  echo "✅ Succès : ${TOTAL_OK}"
  echo "❌ Échecs : ${TOTAL_ERR}"
  echo ""
  echo "📁 Rapport complet : ${REPORT_FILE}"
} >> "${REPORT_FILE}"

# === Envoi email ===
if command -v mail >/dev/null 2>&1; then
  cat "${REPORT_FILE}" | mail -s "${MAIL_SUBJECT}" "${ADMIN_EMAIL}"
  echo "📧 Rapport envoyé à ${ADMIN_EMAIL}"
else
  echo "⚠️  mailx/mailutils non installé — rapport non envoyé."
fi

# === Alerte Slack / Discord ===
if [ -n "${WEBHOOK_URL}" ] && [ "${TOTAL_ERR}" -gt 0 ]; then
  MESSAGE="🚨 *Inpulse-AI Clone CRON Alert* — ${DATE_TODAY}%0A❌ ${TOTAL_ERR} échec(s) détecté(s)%0A✅ ${TOTAL_OK} succès%0A🔍 Voir le rapport complet : ${REPORT_FILE}"
  curl -s -X POST -H "Content-Type: application/json" \
       -d "{\"text\": \"${MESSAGE}\"}" "${WEBHOOK_URL}" >/dev/null 2>&1 && \
       echo "📨 Alerte envoyée via Webhook (${WEBHOOK_URL})"
else
  echo "✅ Aucun échec détecté, aucune alerte envoyée."
fi

echo "🩺 Rapport généré : ${REPORT_FILE}"
