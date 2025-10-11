#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
==============================================================
📜 Script : post_pipeline_job.py
--------------------------------------------------------------
Tâche automatisée exécutée juste après le pipeline nightly :
1️⃣ Cherche le dernier CSV de ventes réelles (data/real_sales_*)
2️⃣ Exécute l’ingestion via ingest_actuals.py
3️⃣ Rafraîchit les vues SQL dashboard
4️⃣ Journalise dans pipeline_runs
==============================================================
"""

import os
import sys
import glob
import subprocess
from datetime import datetime
from dotenv import load_dotenv

# === Initialisation des chemins ===
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
PROJECT_ROOT = os.path.abspath(os.path.join(BACKEND_DIR, ".."))
DATA_DIR = os.path.join(PROJECT_ROOT, "data")

if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

# === Chargement environnement ===
dotenv_backend = os.path.join(BACKEND_DIR, ".env")
dotenv_root = os.path.join(PROJECT_ROOT, ".env")
load_dotenv(dotenv_backend if os.path.exists(dotenv_backend) else dotenv_root)

# === Imports backend ===
from backend.db import SessionLocal
from backend.models.pipeline_run import PipelineRun
from backend.services.forecasting import refresh_dashboard_views

# ============================================================
# 🔍 Trouver le dernier CSV
# ============================================================
def find_latest_csv():
    """Retourne le chemin du dernier fichier data/real_sales_*.csv."""
    pattern = os.path.join(DATA_DIR, "real_sales_*.csv")
    files = sorted(glob.glob(pattern))
    if not files:
        return None
    return files[-1]


# ============================================================
# 🚀 Main
# ============================================================
def main():
    print("🚀 Exécution du post_pipeline_job.py")
    start_time = datetime.now()
    db = SessionLocal()

    # Crée un PipelineRun pour suivi
    run = PipelineRun(
        run_type="post-nightly",
        triggered_by="system",
        status="RUNNING",
        started_at=start_time,
        log_messages="Démarrage post_pipeline_job",
    )
    db.add(run)
    db.commit()
    db.refresh(run)

    try:
        # === 1️⃣ Trouver le CSV ===
        csv_path = find_latest_csv()
        if not csv_path:
            raise FileNotFoundError("Aucun fichier real_sales_*.csv trouvé dans data/")

        print(f"📂 CSV trouvé : {csv_path}")

        # === 2️⃣ Ingestion réelle ===
        print("📥 Lancement de l’ingestion des ventes réelles...")
        result = subprocess.run(
            [
                sys.executable,
                os.path.join(BACKEND_DIR, "scripts", "ingest_actuals.py"),
                "--csv", csv_path,
                "--verbose",
            ],
            capture_output=True,
            text=True
        )

        print(result.stdout)
        if result.returncode != 0:
            raise RuntimeError(f"Ingestion échouée : {result.stderr}")

        # === 3️⃣ Rafraîchissement des vues ===
        print("🔄 Rafraîchissement des vues dashboard...")
        refresh_dashboard_views(db)

        # === 4️⃣ Fin OK ===
        run.status = "SUCCESS"
        run.ended_at = datetime.now()
        run.duration_seconds = (run.ended_at - start_time).total_seconds()
        run.log_messages += "\nPost-pipeline job terminé avec succès."
        db.commit()

        print(f"✅ Post-pipeline terminé en {run.duration_seconds:.2f}s")

    except Exception as e:
        db.rollback()
        run.status = "FAILED"
        run.ended_at = datetime.now()
        run.duration_seconds = (run.ended_at - start_time).total_seconds()
        run.log_messages += f"\nErreur : {e}"
        db.commit()
        print(f"❌ Erreur durant le post-pipeline : {e}")

    finally:
        db.close()


# ============================================================
# 🧭 Entrée CLI
# ============================================================
if __name__ == "__main__":
    main()
