#!/usr/bin/env bash
# ==========================================================
# ♻️ Délice’Go – Auto Recovery & Alerting (Phase 10.3.5 Stable ✅)
# ----------------------------------------------------------
# Vérifie la santé du backend et redémarre automatiquement
# après 3 échecs consécutifs.
# Notifications :
#   - Slack (si SLACK_WEBHOOK_URL défini dans .env)
#   - Mail (sendmail/mailx si disponible)
#
# 🕒 Exemple CRON (toutes les 10 minutes) :
# */10 * * * * cd /Users/lolo/code/laurentdivet/dotfiles/nouveauprojet/site/test_inpulse_clone && PYTHONPATH=. backend/scripts/cron/cron_auto_recovery.sh >> backend/logs/cron_auto_recovery.log 2>&1
# ==========================================================

set -euo pipefail

# === Détermination du chemin réel du projet ===
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_ROOT="$(dirname "$(dirname "$(dirname "$SCRIPT_DIR")")")"
cd "$PROJECT_ROOT" || exit 1

# === Répertoires et fichiers ===
LOG_DIR="$PROJECT_ROOT/backend/logs"
HEALTH_LOG="$LOG_DIR/healthcheck_latest.log"
RESTART_LOG="$LOG_DIR/restart.log"
FAILED_COUNT_FILE="$LOG_DIR/.health_failed_count"
MAX_FAILS=3
mkdir -p "$LOG_DIR"

# ==========================================================
# 🌱 Détection du .env (racine ou backend)
# ==========================================================
if [ -f "$PROJECT_ROOT/.env" ]; then
  ENV_FILE="$PROJECT_ROOT/.env"
elif [ -f "$PROJECT_ROOT/backend/.env" ]; then
  ENV_FILE="$PROJECT_ROOT/backend/.env"
else
  ENV_FILE=""
fi

if [ -n "$ENV_FILE" ]; then
  SLACK_URL="$(grep -E '^SLACK_WEBHOOK_URL=' "$ENV_FILE" | cut -d '=' -f2- || true)"
else
  echo "⚠️  Aucun fichier .env trouvé – Slack désactivé."
  SLACK_URL=""
fi

# ==========================================================
# 🧰 Dépendances disponibles
# ==========================================================
HAS_JQ=$(command -v jq >/dev/null 2>&1 && echo 1 || echo 0)
HAS_MAIL=$(command -v mail >/dev/null 2>&1 && echo 1 || echo 0)

# ==========================================================
# 📧 Notification mail
# ==========================================================
MAIL_TO="laurentdivet@icloud.com"
MAIL_SUBJECT="🚨 Délice’Go Backend redémarré automatiquement"

# ==========================================================
# 🧠 Fonctions utilitaires
# ==========================================================
timestamp() { date '+%Y-%m-%d %H:%M:%S'; }
log() { echo "[$(timestamp)] $*" | tee -a "$RESTART_LOG"; }

# ==========================================================
# 🚦 Lancer le HealthCheck
# ==========================================================
log "🔍 Vérification automatique de la santé du backend..."
PYTHONPATH=. python backend/scripts/check_system_health.py >"$HEALTH_LOG" 2>&1 || true

# ==========================================================
# 🚨 Détection d’échec et redémarrage si besoin
# ==========================================================
if grep -q "💥 Un ou plusieurs checks ont échoué" "$HEALTH_LOG"; then
  fails=$(cat "$FAILED_COUNT_FILE" 2>/dev/null || echo 0)
  fails=$((fails + 1))
  echo "$fails" >"$FAILED_COUNT_FILE"
  log "❌ HealthCheck FAILED ($fails/$MAX_FAILS)"

  if [ "$fails" -ge "$MAX_FAILS" ]; then
    log "⚠️  $MAX_FAILS échecs consécutifs → redémarrage du backend..."
    pkill -f "uvicorn backend.main:app" >/dev/null 2>&1 || true
    sleep 2

    PYTHONPATH=. nohup uvicorn backend.main:app --reload \
      >"$LOG_DIR/backend_restart_$(date '+%Y%m%d_%H%M%S').log" 2>&1 &
    echo 0 >"$FAILED_COUNT_FILE"
    log "✅ Backend redémarré automatiquement avec succès."

    # ======================================================
    # 🔔 Notifications
    # ======================================================

    # --- Slack ---
    if [ -n "$SLACK_URL" ]; then
      msg="🚨 *Délice’Go Backend redémarré automatiquement* à $(timestamp)"
      if [ "$HAS_JQ" -eq 1 ]; then
        payload=$(jq -n --arg text "$msg" '{text:$text}')
        curl -s -X POST -H 'Content-type: application/json' \
          --data "$payload" "$SLACK_URL" >/dev/null 2>&1 || true
      else
        curl -s -X POST -H 'Content-type: application/json' \
          --data "{\"text\": \"$msg\"}" "$SLACK_URL" >/dev/null 2>&1 || true
      fi
      log "📤 Notification Slack envoyée."
    fi

    # --- Mail ---
    if [ "$HAS_MAIL" -eq 1 ]; then
      {
        echo "Le backend Délice’Go a été redémarré automatiquement à $(timestamp)."
        echo
        echo "--"
        echo "Système Auto-Recovery Délice’Go"
      } | mail -s "$MAIL_SUBJECT" "$MAIL_TO"
      log "📧 Mail envoyé à $MAIL_TO."
    else
      log "⚠️  Commande 'mail' indisponible — envoi email impossible."
    fi
  fi
else
  echo 0 >"$FAILED_COUNT_FILE"
  log "✅ HealthCheck OK (compteur réinitialisé)"
fi

log "🏁 Fin du cycle de vérification."
echo
