#!/usr/bin/env bash
# ============================================================
# 🔍 Script : check_routes_health.sh
# ------------------------------------------------------------
# Compare le rapport des routes FastAPI entre deux exécutions.
# Si une route a disparu ou changé de méthode → alerte Slack.
# ------------------------------------------------------------
# Usage :
#   bash backend/scripts/check_routes_health.sh
# ============================================================

set -euo pipefail

BASE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
EXPORT_DIR="$BASE_DIR/backend/exports"
PREVIOUS_JSON="$EXPORT_DIR/routes_report_previous.json"
CURRENT_JSON="$EXPORT_DIR/routes_report.json"
LOG_FILE="$EXPORT_DIR/routes_health_check.log"

# === Slack configuration ===
SLACK_WEBHOOK_URL="${SLACK_WEBHOOK_URL:-}"
ALERT_TITLE="⚠️ Alerte Monitoring Inpulse-AI"
ALERT_CHANNEL="Monitoring"

# ============================================================
# 1️⃣ Génération du rapport actuel
# ============================================================
echo "🔄 Génération du rapport des routes actuelles..."
PYTHONPATH="$BASE_DIR" python3 "$BASE_DIR/backend/scripts/verify_routes.py" --json > /dev/null

# Si aucun précédent rapport, on crée une base de comparaison
if [[ ! -f "$PREVIOUS_JSON" ]]; then
  echo "📁 Aucun rapport précédent, création de la base."
  cp "$CURRENT_JSON" "$PREVIOUS_JSON"
  exit 0
fi

# ============================================================
# 2️⃣ Comparaison entre les deux rapports
# ============================================================
echo "🧩 Comparaison des rapports..."
DIFF_RESULT=$(diff -u <(jq -S . "$PREVIOUS_JSON") <(jq -S . "$CURRENT_JSON") || true)

if [[ -z "$DIFF_RESULT" ]]; then
  echo "✅ Aucune différence détectée dans les routes." | tee -a "$LOG_FILE"
  exit 0
fi

echo "⚠️ Des différences ont été détectées !" | tee -a "$LOG_FILE"
echo "$DIFF_RESULT" | tee -a "$LOG_FILE"

# ============================================================
# 3️⃣ Alerte Slack (si configurée)
# ============================================================
if [[ -n "$SLACK_WEBHOOK_URL" ]]; then
  PAYLOAD=$(jq -n \
    --arg text "$ALERT_TITLE - Changements détectés dans les routes API" \
    --arg diff "```$DIFF_RESULT```" \
    '{text: $text, attachments: [{color: "#ffcc00", text: $diff}]}' )

  curl -s -X POST -H "Content-type: application/json" \
    --data "$PAYLOAD" "$SLACK_WEBHOOK_URL" > /dev/null

  echo "📤 Alerte envoyée sur Slack ($ALERT_CHANNEL)"
else
  echo "💡 Aucune URL Slack configurée. Variable SLACK_WEBHOOK_URL absente."
fi

# ============================================================
# 4️⃣ Sauvegarde du rapport actuel comme référence
# ============================================================
cp "$CURRENT_JSON" "$PREVIOUS_JSON"
echo "💾 Rapport mis à jour pour la prochaine comparaison."
echo "📝 Log écrit dans : $LOG_FILE"
bash backend/scripts/notify_all.sh error "Le cron nightly a échoué ❌" "Inpulse-AI Monitoring"
