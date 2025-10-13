#!/usr/bin/env bash
# ==========================================================
# 📢 Script : notify_all.sh
# ----------------------------------------------------------
# Envoie une notification MLOps (succès / échec / info)
# vers Slack, Discord, Email et journalise dans la base
# via l'API FastAPI /monitoring/alerts.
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
BACKEND_ENV="${PROJECT_ROOT}/backend/.env"

# === Chargement du fichier .env ===
if [ -f "${BACKEND_ENV}" ]; then
  # shellcheck disable=SC1090
  source "${BACKEND_ENV}"
  echo "🔎 Variables d'environnement chargées depuis backend/.env"
elif [ -f "${ENV_FILE}" ]; then
  # shellcheck disable=SC1090
  source "${ENV_FILE}"
  echo "🔎 Variables d'environnement chargées depuis .env"
else
  echo "⚠️  Aucun fichier .env trouvé — notifications désactivées."
  exit 0
fi

# ==========================================================
# 🧠 Paramètres du message
# ==========================================================
TYPE="${1:-info}"                         # info | success | error | warning
MESSAGE="${2:-Aucune information fournie.}"
TITLE="${3:-Inpulse-AI Clone Notification}"
DATE="$(date '+%Y-%m-%d %H:%M:%S')"
TYPE_UPPER=$(echo "$TYPE" | tr '[:lower:]' '[:upper:]')

# ==========================================================
# 🖌️ Icônes et couleurs
# ==========================================================
case "$TYPE" in
  success) EMOJI="✅"; COLOR="#2ECC71";;
  error)   EMOJI="❌"; COLOR="#E74C3C";;
  warning) EMOJI="⚠️"; COLOR="#F1C40F";;
  *)       EMOJI="ℹ️"; COLOR="#3498DB";;
esac

# ==========================================================
# 🔧 Fonctions internes
# ==========================================================

check_webhook() {
  local url="$1"
  local service="$2"
  if [[ -z "$url" ]]; then
    echo "💡 $service non configuré."
    return 1
  fi
  if ! curl -s -o /dev/null --max-time 5 "$url"; then
    echo "⚠️  Impossible d’atteindre le webhook $service (URL invalide ou hors ligne)."
    return 1
  fi
  return 0
}

# --- Slack ---
send_slack() {
  if ! check_webhook "${SLACK_WEBHOOK_URL:-}" "Slack"; then
    return
  fi
  local payload
  payload=$(cat <<EOF
{
  "attachments": [{
    "color": "${COLOR}",
    "blocks": [{
      "type": "section",
      "text": {"type": "mrkdwn", "text": "${EMOJI} *${TITLE}*\n${MESSAGE}\n🕒 _${DATE}_"}
    }]
  }]
}
EOF
)
  if curl -s -X POST -H 'Content-type: application/json' \
      --data "${payload}" "${SLACK_WEBHOOK_URL}" >/dev/null 2>&1; then
    echo "💬 Notification Slack envoyée (${TYPE})."
  else
    echo "⚠️  Échec de l'envoi Slack."
  fi
}

# --- Discord ---
send_discord() {
  if ! check_webhook "${DISCORD_WEBHOOK_URL:-}" "Discord"; then
    return
  fi
  local payload
  payload=$(cat <<EOF
{
  "content": "${EMOJI} **${TITLE}**\n${MESSAGE}\n🕒 ${DATE}"
}
EOF
)
  if curl -s -X POST -H 'Content-Type: application/json' \
      -d "${payload}" "${DISCORD_WEBHOOK_URL}" >/dev/null 2>&1; then
    echo "💬 Notification Discord envoyée (${TYPE})."
  else
    echo "⚠️  Échec de l'envoi Discord."
  fi
}

# --- Email ---
send_email() {
  if [ -z "${ADMIN_EMAIL:-}" ]; then
    echo "💡 Aucun ADMIN_EMAIL configuré dans le .env."
    return
  fi
  local subject="[Inpulse-AI][$TYPE_UPPER] ${TITLE}"
  local body="${MESSAGE}\n\n🕒 ${DATE}\n\n— Inpulse-AI Clone MLOps"
  if command -v mail >/dev/null 2>&1; then
    echo -e "${body}" | mail -s "${subject}" "${ADMIN_EMAIL}"
    echo "📩 Email envoyé à ${ADMIN_EMAIL} (${TYPE})."
  elif command -v sendmail >/dev/null 2>&1; then
    {
      echo "To: ${ADMIN_EMAIL}"
      echo "Subject: ${subject}"
      echo "Content-Type: text/plain; charset=UTF-8"
      echo
      echo -e "${body}"
    } | sendmail -t
    echo "📩 Email envoyé via sendmail (${TYPE})."
  else
    echo "⚠️  mail/mailx/sendmail non installé, email ignoré."
  fi
}

# --- Log API ---
log_to_api() {
  local api_url="${ALERTS_API_URL:-http://127.0.0.1:8000/monitoring/alerts/}"
  local payload
  payload=$(cat <<EOF
{
  "level": "${TYPE_UPPER}",
  "source": "system",
  "message": "${MESSAGE}",
  "sent_to": "slack,discord,email",
  "status": "sent"
}
EOF
)
  if curl -s -X POST -H "Content-Type: application/json" \
       -d "${payload}" "${api_url}" >/dev/null 2>&1; then
    echo "🧾 Alerte enregistrée dans la base (${api_url})."
  else
    echo "⚠️  Impossible d'enregistrer l'alerte dans l'API (${api_url})."
  fi
}

# ==========================================================
# 🚀 Exécution globale
# ==========================================================
echo "🚀 Envoi de la notification (${TYPE_UPPER})..."
send_slack
send_discord
send_email
log_to_api
echo "🏁 Notifications terminées à ${DATE}."
