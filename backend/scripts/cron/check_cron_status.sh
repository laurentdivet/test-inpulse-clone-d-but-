#!/bin/bash
LOG_DIR="/Users/lolo/code/laurentdivet/dotfiles/nouveauprojet/site/test_inpulse_clone/backend/logs"

echo "=========================================================="
echo "🧭  Inpulse-AI Clone — Cron Status Dashboard (Laurent Divet)"
echo "=========================================================="

for task in nightly incremental refresh; do
  log_file=$(ls -t "$LOG_DIR"/cron_${task}_*.log 2>/dev/null | head -n 1)
  if [[ -f "$log_file" ]]; then
    last_line=$(tail -n 1 "$log_file")
    echo "🕒 $task → ${log_file##*/}"
    echo "    ↳ ${last_line}"
  else
    echo "⚠️ Aucun log trouvé pour $task"
  fi
  echo "----------------------------------------------------------"
done
