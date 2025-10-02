#!/bin/bash
# 🛑 Stopper Backend + Frontend

# Récupérer les PID des processus lancés par run_all.sh
PIDS=$(ps aux | grep -E "python app.py|npm run dev" | grep -v grep | awk '{print $2}')

if [ -z "$PIDS" ]; then
  echo "❌ Aucun service DéliceGo en cours."
else
  echo "🛑 Arrêt des processus : $PIDS"
  kill $PIDS
  echo "✅ Tous les services ont été stoppés."
fi
