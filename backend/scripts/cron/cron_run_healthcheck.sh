#!/usr/bin/env bash
# ============================================================
# 🩺 Délice’Go - Smart HealthCheck Cron (v10.8.5)
# ------------------------------------------------------------
# Vérifie chaque nuit la santé du backend :
#  - Exécute check_system_health.py
#  - Stocke le log daté
#  - Envoie une notif Slack uniquement en cas d’échec
# ============================================================

set -euo pipefail

# === 📂 Répertoires ===
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
LOG_DIR="${PROJECT_ROOT}/backend/logs"
SCRIPT="${PROJECT_ROOT}/backend/scripts/check_system_health.py"

mkdir -p "${LOG_DIR}"

# === 🕒 Date et fichiers ===
NOW="$(date '+%Y-%m-%d_%H-%M-%S')"
LOG_FILE="${LOG_DIR}/healthcheck_${NOW}.log"
LATEST_LOG="${LOG_DIR}/healthcheck_latest.log"

# === ⚙️ Python & environnement ===
cd "${PROJECT_ROOT}"
export PYTHONPATH=.
export PATH="/usr/local/bin:$PATH"

# === 🚦 Exécution du healthcheck ===
echo "[$(date '+%Y-%m-%d %H:%M:%S')] 🚀 Running system health check..."
if python "${SCRIPT}" > "${LOG_FILE}" 2>&1; then
    echo "✅ HealthCheck OK @ ${NOW}"
    ln -sf "${LOG_FILE}" "${LATEST_LOG}"
    exit 0
else
    echo "❌ HealthCheck FAILED @ ${NOW}"
    ln -sf "${LOG_FILE}" "${LATEST_LOG}"

    # === 🔔 Notification Slack (optionnelle) ===
    if [ -n "${HEALTHCHECK_WEBHOOK_URL:-}" ]; then
        MESSAGE="💥 HealthCheck ÉCHEC sur Délice’Go (${HOSTNAME:-local})
📅 ${NOW}
Consulte le log : ${LOG_FILE}"
        curl -X POST -H 'Content-type: application/json' \
            --data "{\"text\":\"${MESSAGE}\"}" \
            "${HEALTHCHECK_WEBHOOK_URL}" >/dev/null 2>&1 || true
        echo "📤 Slack notification sent."
    fi

    exit 1
fi
