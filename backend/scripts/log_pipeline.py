#!/usr/bin/env python3
"""
Script de logging pour les exécutions du pipeline (Inpulse-AI Clone).
Insère une ligne dans la table pipeline_runs avec :
- run_type (nightly/hourly)
- status (OK/FAIL)
- started_at / finished_at
- durée en secondes
- fichier de log associé
"""

import os
import sys
from datetime import datetime
from dotenv import load_dotenv
from sqlalchemy.orm import Session
from db import SessionLocal
from models import PipelineRun, RunTypeEnum, StatusEnum

# Charger .env
load_dotenv()

def log_pipeline(run_type: str, status: str, started_at: str, finished_at: str, log_file: str):
    """Insère un enregistrement dans pipeline_runs"""
    db: Session = SessionLocal()
    try:
        start_dt = datetime.fromisoformat(started_at)
        end_dt = datetime.fromisoformat(finished_at)
        duration = int((end_dt - start_dt).total_seconds())

        record = PipelineRun(
            run_type=RunTypeEnum(run_type),
            status=StatusEnum(status),
            started_at=start_dt,
            finished_at=end_dt,
            duration_seconds=duration,
            log_file=log_file
        )

        db.add(record)
        db.commit()
        print(f"✅ Log pipeline inséré ({run_type}, {status}, durée {duration}s, log={log_file})")

    except Exception as e:
        db.rollback()
        print(f"❌ Erreur lors de l'insertion dans pipeline_runs : {e}")
    finally:
        db.close()


if __name__ == "__main__":
    if len(sys.argv) < 6:
        print("❌ Usage: log_pipeline.py <run_type> <status> <started_at> <finished_at> <log_file>")
        print("   Exemple: log_pipeline.py nightly OK '2025-10-04T06:00:00' '2025-10-04T06:00:12' logs/pipeline_nightly.log")
        sys.exit(1)

    run_type = sys.argv[1]       # nightly / hourly
    status = sys.argv[2]         # OK / FAIL
    started_at = sys.argv[3]     # ISO format YYYY-MM-DDTHH:MM:SS
    finished_at = sys.argv[4]    # ISO format YYYY-MM-DDTHH:MM:SS
    log_file = sys.argv[5]

    log_pipeline(run_type, status, started_at, finished_at, log_file)
