#!/usr/bin/env bash
# ==========================================================
# 📢 Script : notify_all.sh
# ----------------------------------------------------------
# Envoie une notification MLOps (succès / échec / info)
# vers Slack, Discord et Email selon les variables .env.
# ==========================================================

set -euo pipefail

# === Configuration ===
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
ENV_FILE="${PROJECT_ROOT}/.env"

# Charger les variables d’environnement
if [ -f "${ENV_FILE}" ]; then
  set -a
  source "${ENV_FILE}"
  set +a
else
  echo "⚠️  Aucun fichier .env trouvé, notifications désactivées."
  exit 0
fi

# === Paramètres du message ===
TYPE="${1:-info}"               # info | success | error
MESSAGE="${2:-Aucune information fournie}"
TITLE="${3:-Inpulse-AI Clone Notification}"
DATE="$(date '+%Y-%m-%d %H:%M:%S')"

# === Fonctions d’envoi ===

send_slack() {
  if [ -n "${SLACK_WEBHOOK_URL:-}" ]; then
    local emoji color
    case "$TYPE" in
      success) emoji="✅"; color="#2ECC71" ;;
      error)   emoji="❌"; color="#E74C3C" ;;
      *)       emoji="ℹ️"; color="#3498DB" ;;
    esac
    curl -s -X POST -H 'Content-type: application/json' \
      --data "{\"attachments\": [{\"color\": \"${color}\", \"text\": \"${emoji} *${TITLE}*\n${MESSAGE}\n🕒 ${DATE}\"}]}" \
      "${SLACK_WEBHOOK_URL}" >/dev/null 2>&1 && \
      echo "💬 Notification Slack envoyée."
  else
    echo "⚠️ Slack non configuré (SLACK_WEBHOOK_URL manquant)."
  fi
}

send_discord() {
  if [ -n "${DISCORD_WEBHOOK_URL:-}" ]; then
    local emoji
    case "$TYPE" in
      success) emoji="✅" ;;
      error)   emoji="❌" ;;
      *)       emoji="ℹ️" ;;
    esac
    curl -s -X POST -H 'Content-Type: application/json' \
      -d "{\"content\": \"${emoji} **${TITLE}**\n${MESSAGE}\n🕒 ${DATE}\"}" \
      "${DISCORD_WEBHOOK_URL}" >/dev/null 2>&1 && \
      echo "💬 Notification Discord envoyée."
  fi
}

send_email() {
  if [ -n "${ADMIN_EMAIL:-}" ]; then
    local subject="[$(echo ${TYPE^^})] ${TITLE}"
    if command -v mail >/dev/null 2>&1; then
      echo -e "${MESSAGE}\n\n🕒 ${DATE}\n\nInpulse-AI Clone" | mail -s "${subject}" "${ADMIN_EMAIL}"
      echo "📩 Email envoyé à ${ADMIN_EMAIL}."
    else
      echo "⚠️  mailutils/mailx non installé, email ignoré."
    fi
  fi
}

# === Exécution des canaux disponibles ===
echo "🚀 Envoi de la notification : ${TYPE^^}"
send_slack
send_discord
send_email
echo "🏁 Notifications terminées."
