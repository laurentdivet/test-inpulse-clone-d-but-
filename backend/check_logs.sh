#!/bin/bash
# Script de consultation des logs du pipeline Inpulse-AI Clone
# Usage:
#   ./check_logs.sh          -> affiche les 20 dernières lignes
#   ./check_logs.sh --follow -> suit les logs en direct (streaming)

LOG_DIR="logs"

if [ ! -d "$LOG_DIR" ]; then
  echo "❌ Le dossier $LOG_DIR n'existe pas. Lance d'abord un run_all.sh ou run_incremental.sh."
  exit 1
fi

if [ "$1" == "--follow" ]; then
  echo "================= 📡 Suivi en temps réel des logs ================="
  echo "👉 CTRL+C pour quitter"
  echo ""
  tail -f "$LOG_DIR"/pipeline_*.log
  exit 0
fi

echo "================= 📖 Dernières lignes pipeline_nightly.log ================="
if [ -f "$LOG_DIR/pipeline_nightly.log" ]; then
  tail -n 20 "$LOG_DIR/pipeline_nightly.log"
else
  echo "⚠️ Aucun fichier pipeline_nightly.log trouvé."
fi

echo ""
echo "================= 📖 Dernières lignes pipeline_hourly.log =================="
if [ -f "$LOG_DIR/pipeline_hourly.log" ]; then
  tail -n 20 "$LOG_DIR/pipeline_hourly.log"
else
  echo "⚠️ Aucun fichier pipeline_hourly.log trouvé."
fi
