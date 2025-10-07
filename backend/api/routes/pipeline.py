# backend/api/routes/pipeline.py
"""
============================================================
Route : Pipeline API
------------------------------------------------------------
Expose les endpoints pour piloter le pipeline de prévision :
 - POST /pipeline/run     → lance le pipeline immédiatement
 - GET  /pipeline/status  → récupère l’état du dernier log
============================================================
"""

import os
import time
import subprocess
from fastapi import APIRouter, HTTPException
from backend.services.logging_config import get_logger

# ============================================================
# ⚙️ Configuration du routeur
# ============================================================
router = APIRouter(prefix="/pipeline", tags=["Pipeline"])
log = get_logger("api.pipeline")

LOG_PATH = os.path.join("backend", "logs", "pipeline.log")

# ============================================================
# 🚀 Exécution manuelle du pipeline
# ============================================================
@router.post("/run")
def run_pipeline_now():
    """
    Lance immédiatement le pipeline complet (synchrone).
    Exécute le script backend/scripts/run_pipeline.py avec le type "adhoc".
    """
    try:
        log.info("🔄 Exécution manuelle du pipeline (type=adhoc)")
        result = subprocess.run(
            ["python3", "backend/scripts/run_pipeline.py", "--type", "adhoc"],
            capture_output=True,
            text=True,
            timeout=3600,  # 1h max
        )

        # Résumé (tronqué pour éviter surcharge)
        stdout_tail = result.stdout[-1000:] if result.stdout else ""
        stderr_tail = result.stderr[-1000:] if result.stderr else ""

        response = {
            "returncode": result.returncode,
            "stdout": stdout_tail,
            "stderr": stderr_tail,
            "success": result.returncode == 0,
        }

        if result.returncode != 0:
            log.error(f"❌ Pipeline échoué (code {result.returncode})")
        else:
            log.info("✅ Pipeline exécuté avec succès (adhoc)")

        return response

    except subprocess.TimeoutExpired:
        log.error("⏰ Timeout du pipeline (1h max atteinte)")
        raise HTTPException(status_code=504, detail="Pipeline timeout après 1h d'exécution")
    except Exception as e:
        log.exception(f"💥 Erreur lors de l'exécution du pipeline : {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================
# 📊 Statut du pipeline
# ============================================================
@router.get("/status")
def get_pipeline_status():
    """
    Retourne un résumé du dernier log du pipeline :
     - taille du fichier
     - dernière modification
    """
    try:
        if not os.path.exists(LOG_PATH):
            return {"ok": False, "message": "Aucun log de pipeline trouvé."}

        st = os.stat(LOG_PATH)
        info = {
            "log_path": LOG_PATH,
            "log_size": st.st_size,
            "last_updated": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(st.st_mtime)),
        }

        return {"ok": True, "log": info}

    except Exception as e:
        log.error(f"Erreur lors de la lecture du statut pipeline : {e}")
        raise HTTPException(status_code=500, detail=str(e))
