#!/usr/bin/env bash
# ==========================================================
# 🩺 Délice’Go – Check CRON Health (Phase 10.4 Stable ✅)
# ----------------------------------------------------------
# Vérifie l’état de tous les jobs CRON :
#   - nightly / incremental / hourly / refresh
#   - healthcheck / auto-recovery
#
# Génère un rapport complet :
#   - ✅ Email à l’administrateur
#   - ⚠️ Alerte Slack/Discord en cas d’échec
#
# 🕒 Exemple CRON (chaque matin à 8h) :
# 0 8 * * * cd /Users/lolo/code/laurentdivet/dotfiles/nouveauprojet/site/test_inpulse_clone && PYTHONPATH=. backend/scripts/cron/check_cron_health.sh >> backend/logs/cron_health_report.log 2>&1
# ==========================================================

set -euo pipefail

# === 🧭 Navigation vers la racine du projet ===
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
LOG_DIR="${PROJECT_ROOT}/backend/logs"
REPORT_DIR="${LOG_DIR}/reports"

# === 📅 Dates utiles ===
DATE_TODAY=$(date +"%Y-%m-%d")
if date -v-1d +%Y-%m-%d >/dev/null 2>&1; then
  DATE_YESTERDAY=$(date -v-1d +"%Y-%m-%d")
else
  DATE_YESTERDAY=$(date -d "yesterday" +"%Y-%m-%d")
fi

mkdir -p "${REPORT_DIR}"
REPORT_FILE="${REPORT_DIR}/cron_health_${DATE_TODAY}.txt"

# === ⚙️ Configuration alertes ===
ADMIN_EMAIL="laurentdivet@icloud.com"
MAIL_SUBJECT="📊 Rapport CRON Délice’Go — ${DATE_TODAY}"

# Slack ou Discord Webhook
WEBHOOK_URL="https://hooks.slack.com/services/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"
# Pour Discord, remplacer par :
# WEBHOOK_URL="https://discord.com/api/webhooks/TON_ID/TON_TOKEN"

# === 🧾 En-tête du rapport ===
{
  echo "============================================================"
  echo "🧠 Rapport de santé CRON — Délice’Go"
  echo "📅 Date : ${DATE_TODAY}"
  echo "============================================================"
  echo ""
} > "${REPORT_FILE}"

# === 🔍 Fonction d’analyse ===
analyze_log() {
  local pattern="$1"
  local title="$2"
  local log_file

  log_file=$(find "${LOG_DIR}" -type f \( -name "${pattern}_${DATE_TODAY}.log" -o -name "${pattern}_${DATE_YESTERDAY}.log" \) | sort | tail -n 1)

  echo "📘 ${title}" >> "${REPORT_FILE}"
  echo "────────────────────────────────────────────────────────────" >> "${REPORT_FILE}"

  if [ -z "${log_file}" ]; then
    echo "⚠️  Aucun log trouvé pour ${title}" >> "${REPORT_FILE}"
    echo "" >> "${REPORT_FILE}"
    return
  fi

  if grep -q "❌" "${log_file}"; then
    echo "❌ Erreur détectée dans le log : ${log_file}" >> "${REPORT_FILE}"
    tail -n 5 "${log_file}" >> "${REPORT_FILE}"
  elif grep -q "✅" "${log_file}"; then
    echo "✅ Exécution réussie" >> "${REPORT_FILE}"
    grep "✅" "${log_file}" | tail -n 2 >> "${REPORT_FILE}"
  else
    echo "⚠️  Aucune trace explicite de succès ou d’échec dans ${log_file}" >> "${REPORT_FILE}"
  fi
  echo "" >> "${REPORT_FILE}"
}

# === 📋 Liste des jobs à vérifier ===
analyze_log "cron_refresh"       "Rafraîchissement des vues SQL (04h00)"
analyze_log "cron_nightly"       "Pipeline complet Nightly (06h00)"
analyze_log "cron_incremental"   "Pipeline Incrémental (toutes les 6h)"
analyze_log "cron_hourly"        "Pipeline Léger (toutes les heures)"
analyze_log "cron_auto_recovery" "Auto Recovery & Monitoring (toutes les 10 min)"
analyze_log "cron_db_healthcheck" "Healthcheck DB (03h00)"

# === 📊 Synthèse globale ===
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

# === 📧 Envoi du rapport par mail ===
if command -v mail >/dev/null 2>&1; then
  mail -s "${MAIL_SUBJECT}" "${ADMIN_EMAIL}" < "${REPORT_FILE}" && \
  echo "📧 Rapport envoyé à ${ADMIN_EMAIL}"
else
  echo "⚠️  mail/mailx non installé — rapport non envoyé."
fi

# === 📢 Envoi d’une alerte Slack/Discord en cas d’échec ===
if [ -n "${WEBHOOK_URL}" ] && [ "${TOTAL_ERR}" -gt 0 ]; then
  MESSAGE="🚨 *Délice’Go CRON Alert* — ${DATE_TODAY}\n❌ ${TOTAL_ERR} échec(s) détecté(s)\n✅ ${TOTAL_OK} succès\n📁 Rapport : ${REPORT_FILE}"
  curl -s -X POST -H "Content-Type: application/json" \
       -d "{\"text\": \"${MESSAGE}\"}" "${WEBHOOK_URL}" >/dev/null 2>&1 && \
       echo "📨 Alerte envoyée via Webhook (${WEBHOOK_URL})"
else
  echo "✅ Aucun échec détecté, aucune alerte envoyée."
fi

echo "🩺 Rapport généré : ${REPORT_FILE}"
exit 0
