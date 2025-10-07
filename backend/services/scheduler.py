#!/usr/bin/env python3
"""
============================================================
Service : scheduler.py
------------------------------------------------------------
🎯 Planifie l’exécution automatique du pipeline complet
(Inpulse-AI Clone) à heure fixe via APScheduler.

Fonctionnalités :
- Déclenche le script run_pipeline.py chaque nuit (par défaut 03:00)
- Utilise subprocess.Popen pour un lancement non bloquant
- Journalise toutes les exécutions
============================================================
"""

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
import atexit
import os
import subprocess
from backend.services.logging_config import get_logger

# ============================================================
# ⚙️ Configuration
# ============================================================
log = get_logger("scheduler")


def start_scheduler():
    """
    Démarre le planificateur de tâches (APSCHEDULER)
    pour exécuter le pipeline à une heure précise chaque jour.
    """
    hour = int(os.getenv("SCHEDULE_HOUR", 3))
    minute = int(os.getenv("SCHEDULE_MINUTE", 0))

    scheduler = BackgroundScheduler()

    def _job():
        """Tâche exécutée selon la planification."""
        log.info("🕒 [Scheduler] Lancement automatique du pipeline nightly...")
        try:
            subprocess.Popen(
                ["python3", "backend/scripts/run_pipeline.py", "--type", "nightly", "--triggered_by", "scheduler"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            log.info("🚀 run_pipeline lancé en tâche de fond (non bloquant).")
        except Exception as e:
            log.error(f"💥 Échec du lancement du pipeline programmé : {e}")

    # Ajouter la tâche planifiée
    scheduler.add_job(_job, CronTrigger(hour=hour, minute=minute))
    scheduler.start()

    # S'assurer que le scheduler se ferme proprement à l'arrêt du process
    atexit.register(lambda: scheduler.shutdown(wait=False))

    log.info(f"✅ Scheduler démarré : exécution quotidienne à {hour:02d}:{minute:02d}")
    print(f"✅ Scheduler démarré : pipeline prévu chaque jour à {hour:02d}:{minute:02d}")


# ============================================================
# 🧪 Exécution directe (debug)
# ============================================================
if __name__ == "__main__":
    print("🔧 Démarrage manuel du scheduler pour test...")
    start_scheduler()
    import time
    try:
        while True:
            time.sleep(60)
    except KeyboardInterrupt:
        print("🛑 Scheduler arrêté manuellement.")
