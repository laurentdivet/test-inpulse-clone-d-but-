#!/usr/bin/env bash
# ============================================================
# 🚨 Script : cron_alerte_auto.sh
# ------------------------------------------------------------
# Surveille automatiquement l’état du pipeline Inpulse-AI.
# Étapes :
#   1️⃣ Exécute monitor_pipeline_status.py
#   2️⃣ Lit le rapport JSON généré
#   3️⃣ Analyse les résultats (DB / Cron / Dernier run)
#   4️⃣ Envoie une alerte via notify_all.sh si problème détecté
# ------------------------------------------------------------
# Usage :
#   bash backend/scripts/cron_alerte_auto.sh
# ============================================================

set -euo pipefail

# === Chemins ===
BASE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
EXPORT_DIR="$BASE_DIR/backend/exports"
REPORT_PATH="$EXPORT_DIR/pipeline_status_report.json"
LOG_FILE="$BASE_DIR/backend/logs/cron_alerts.log"

# === Couleurs console ===
YELLOW='\033[1;33m'
RED='\033[0;31m'
GREEN='\033[0;32m'
NC='\033[0m' # reset

echo -e "\n${YELLOW}🔍 Vérification automatique du pipeline...${NC}"
DATE_NOW=$(date '+%Y-%m-%d %H:%M:%S')

# ============================================================
# 1️⃣ Génération du rapport via monitor_pipeline_status.py
# ============================================================
PYTHONPATH="$BASE_DIR" python3 "$BASE_DIR/backend/scripts/monitor_pipeline_status.py" >> "$LOG_FILE" 2>&1

if [[ ! -f "$REPORT_PATH" ]]; then
  echo -e "${RED}❌ Rapport introuvable après exécution de monitor_pipeline_status.py${NC}"
  bash "$BASE_DIR/backend/scripts/notify_all.sh" error "Le rapport pipeline_status_report.json est introuvable ❌" "Alerte Monitoring"
  exit 1
fi

# ============================================================
# 2️⃣ Analyse du JSON avec jq
# ============================================================
if ! command -v jq >/dev/null 2>&1; then
  echo -e "${RED}❌ jq non installé, impossible d’analyser le rapport.${NC}"
  exit 1
fi

HEALTH=$(jq -r '.summary.health // "unknown"' "$REPORT_PATH" 2>/dev/null)
LAST_STATUS=$(jq -r '.pipeline.last_run.status // "UNKNOWN"' "$REPORT_PATH" 2>/dev/null)
SUCCESS_RATE=$(jq -r '.pipeline.success_rate // .global_stats.success_rate // 0' "$REPORT_PATH" 2>/dev/null)
LAST_TYPE=$(jq -r '.pipeline.last_run.run_type // "?"' "$REPORT_PATH" 2>/dev/null)
LAST_DATE=$(jq -r '.pipeline.last_run.ended_at // "?"' "$REPORT_PATH" 2>/dev/null)

echo "🧩 Health: $HEALTH | Dernier run: $LAST_TYPE ($LAST_STATUS) | Succès global: ${SUCCESS_RATE}%"

# ============================================================
# 3️⃣ Conditions de déclenchement d’alerte
# ============================================================
ALERT_MSG=""
ALERT_TYPE="info"

if [[ "$HEALTH" != "ok" && "$HEALTH" != "healthy" ]]; then
  ALERT_TYPE="error"
  ALERT_MSG+="Le rapport global indique une anomalie (${HEALTH}). "
fi

if [[ "$LAST_STATUS" != "SUCCESS" && "$LAST_STATUS" != "OK" ]]; then
  ALERT_TYPE="error"
  ALERT_MSG+="Le dernier run (${LAST_TYPE}) est en échec (${LAST_STATUS}). "
fi

if (( $(echo "$SUCCESS_RATE < 95" | bc -l) )); then
  ALERT_TYPE="warning"
  ALERT_MSG+="Le taux de succès global est bas (${SUCCESS_RATE}%). "
fi

if [[ -z "$ALERT_MSG" ]]; then
  echo -e "${GREEN}✅ Pipeline OK — aucune anomalie détectée (${SUCCESS_RATE}% de réussite).${NC}"
  exit 0
fi

# ============================================================
# 4️⃣ Envoi de la notification via notify_all.sh
# ============================================================
echo -e "${RED}🚨 Alerte détectée : ${ALERT_MSG}${NC}"
bash "$BASE_DIR/backend/scripts/notify_all.sh" "$ALERT_TYPE" "$ALERT_MSG\nDernier run : $LAST_TYPE ($LAST_STATUS) terminé le $LAST_DATE" "Alerte Monitoring Inpulse-AI"

# ============================================================
# 5️⃣ Log
# ============================================================
{
  echo "[$DATE_NOW] Niveau: $ALERT_TYPE"
  echo "Message: $ALERT_MSG"
  echo "Dernier run: $LAST_TYPE ($LAST_STATUS)"
  echo "Succès global: ${SUCCESS_RATE}%"
  echo "---------------------------------------------"
} >> "$LOG_FILE"

echo -e "${YELLOW}📝 Rapport consigné dans $LOG_FILE${NC}"
