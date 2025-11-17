#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🧪 Test d’intégration : Pipeline Nightly (End-to-End)
------------------------------------------------------------
Ce test exécute réellement le script :
    run_pipeline.py --type nightly
et vérifie :
1️⃣ La création d’un PipelineRun
2️⃣ L’insertion de prévisions agrégées (SalesForecast)
3️⃣ La présence de ForecastDetail liés
============================================================
"""

import os
import subprocess
import time
from sqlalchemy import select
from sqlalchemy.orm import Session, noload

from backend.db import get_engine
from backend.models.pipeline_run import PipelineRun
from backend.models.sales_forecast import SalesForecast
from backend.models.forecast_detail import ForecastDetail


# ============================================================
# ⚙️ Configuration et setup
# ============================================================

def get_session():
    """Crée une session SQLAlchemy connectée à la base de test."""
    test_db = os.getenv("DB_NAME_TEST", "inpulse_test")
    engine = get_engine(database=test_db)
    return Session(engine)


# ============================================================
# 🧩 Test principal
# ============================================================

def test_pipeline_nightly_cron(monkeypatch):
    """
    Teste l’exécution complète du pipeline nightly.
    Vérifie que les entités principales sont créées.
    """

    print("\n🚀 Lancement du pipeline nightly en conditions réelles...")

    # Préparer l'environnement
    os.environ["PREDICT_INSERT_DB"] = "true"
    os.environ["DB_NAME"] = os.getenv("DB_NAME_TEST", "inpulse_test")

    # Chemin absolu vers le script run_pipeline.py
    script_path = os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..", "scripts", "run_pipeline.py")
    )

    # Exécuter le pipeline - Utiliser sys.executable pour garantir le même interpréteur Python
    import sys
    result = subprocess.run(
        [sys.executable, script_path, "--type", "nightly"],
        capture_output=True,
        text=True,
        env=os.environ,
    )

    # Logs console du pipeline
    print("📄 Pipeline stdout:")
    print(result.stdout)
    print("⚠️ Pipeline stderr:")
    print(result.stderr)

    # Vérifier que le script s’est exécuté sans crash
    assert result.returncode == 0, "❌ Le pipeline s’est terminé avec une erreur."

    # Laisser MySQL flusher les écritures
    time.sleep(1)

    # Vérifier les entités créées
    session = get_session()

    # --- PipelineRun ---
    # ⚠️ On évite le chargement automatique de alerts (table alert_logs absente dans inpulse_test)
    run = session.scalar(
        select(PipelineRun)
        .options(noload(PipelineRun.alerts))
        .order_by(PipelineRun.created_at.desc())
    )
    assert run is not None, "❌ Aucun PipelineRun trouvé après exécution."
    assert run.status and run.status.lower() in ("success", "completed"), f"❌ Status inattendu : {run.status}"
    print(f"✅ PipelineRun OK → id={run.id}, type={run.run_type}, status={run.status}")

    # --- SalesForecast ---
    forecast = session.scalar(select(SalesForecast).order_by(SalesForecast.id.desc()))
    assert forecast is not None, "❌ Aucun SalesForecast généré."
    print(f"✅ SalesForecast trouvé → id={forecast.id}, date={forecast.date}")

    # --- ForecastDetails ---
    details = session.scalars(
        select(ForecastDetail).where(ForecastDetail.sales_forecast_id == forecast.id)
    ).all()

    assert len(details) > 0, "❌ Aucun ForecastDetail généré."
    print(f"✅ {len(details)} ForecastDetail liés au forecast {forecast.id}")

    print("🎉 Test nightly pipeline : succès complet !")


# ============================================================
# 🧹 Commande d’exécution
# ============================================================
# PYTHONPATH=. pytest -q backend/tests/test_pipeline_nightly_cron.py -s
