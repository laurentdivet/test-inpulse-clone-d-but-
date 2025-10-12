#!/usr/bin/env bash
# ==========================================================
# 📢 Script : notify_all.sh
# ----------------------------------------------------------
# Envoie une notification MLOps (succès / échec / info)
# vers Slack, Discord et Email selon les variables .env.
# ----------------------------------------------------------
# Usage :
#   bash backend/scripts/notify_all.sh <type> "<message>" "<titre>"
# Exemples :
#   bash backend/scripts/notify_all.sh success "Pipeline nightly OK ✅" "Inpulse-AI Clone"
#   bash backend/scripts/notify_all.sh error "Échec modèle XGBoost ❌" "Inpulse-AI Clone"
# ==========================================================

set -euo pipefail

# === Détection du dossier racine ===
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
ENV_FILE="${PROJECT_ROOT}/.env"

# === Chargement du fichier .env ===
if [ -f "${ENV_FILE}" ]; then
  set -a
  source "${ENV_FILE}"
  set +a
else
  echo "⚠️  Aucun fichier .env trouvé à ${ENV_FILE} — notifications désactivées."
  exit 0
fi

# === Paramètres du message ===
TYPE="${1:-info}"                       # info | success | error
MESSAGE="${2:-Aucune information fournie}"
TITLE="${3:-Inpulse-AI Clone Notification}"
DATE="$(date '+%Y-%m-%d %H:%M:%S')"

# === Icônes et couleurs ===
case "$TYPE" in
  success) EMOJI="✅"; COLOR="#2ECC71";;
  error)   EMOJI="❌"; COLOR="#E74C3C";;
  warning) EMOJI="⚠️"; COLOR="#F1C40F";;
  *)       EMOJI="ℹ️"; COLOR="#3498DB";;
esac

# === Slack ===
send_slack() {
  if [ -n "${SLACK_WEBHOOK_URL:-}" ]; then
    curl -s -X POST -H 'Content-type: application/json' \
      --data "{
        \"attachments\": [{
          \"color\": \"${COLOR}\",
          \"blocks\": [
            {\"type\": \"section\", \"text\": {\"type\": \"mrkdwn\", \"text\": \"${EMOJI} *${TITLE}*\n${MESSAGE}\n🕒 _${DATE}_\"}}
          ]
        }]
      }" \
      "${SLACK_WEBHOOK_URL}" >/dev/null 2>&1 && \
      echo "💬 Notification Slack envoyée (${TYPE})." || \
      echo "⚠️  Échec de l'envoi Slack."
  else
    echo "⚠️  Slack non configuré (SLACK_WEBHOOK_URL manquant)."
  fi
}

# === Discord ===
send_discord() {
  if [ -n "${DISCORD_WEBHOOK_URL:-}" ]; then
    curl -s -X POST -H 'Content-Type: application/json' \
      -d "{
        \"content\": \"${EMOJI} **${TITLE}**\n${MESSAGE}\n🕒 ${DATE}\"
      }" \
      "${DISCORD_WEBHOOK_URL}" >/dev/null 2>&1 && \
      echo "💬 Notification Discord envoyée (${TYPE})." || \
      echo "⚠️  Échec de l'envoi Discord."
  else
    echo "⚠️  Discord non configuré (DISCORD_WEBHOOK_URL manquant)."
  fi
}

# === Email ===
send_email() {
  if [ -n "${ADMIN_EMAIL:-}" ]; then
    local subject="[Inpulse-AI] [${TYPE^^}] ${TITLE}"
    if command -v mail >/dev/null 2>&1; then
      echo -e "${MESSAGE}\n\n🕒 ${DATE}\n\n— Inpulse-AI Clone" | mail -s "${subject}" "${ADMIN_EMAIL}"
      echo "📩 Email envoyé à ${ADMIN_EMAIL} (${TYPE})."
    else
      echo "⚠️  mailutils/mailx non installé, email ignoré."
    fi
  else
    echo "⚠️  Aucun ADMIN_EMAIL configuré dans le .env."
  fi
}

# === Exécution des canaux disponibles ===
echo "🚀 Envoi de la notification (${TYPE^^})..."
send_slack
send_discord
send_email
echo "🏁 Notifications terminées à ${DATE}."
