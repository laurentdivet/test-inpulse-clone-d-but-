#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🧪 Test end-to-end : pipeline nightly complet
------------------------------------------------------------
Valide le pipeline complet d’Inpulse-AI Clone :
- Création d’un PipelineRun
- Préparation du dataset
- Entraînement du modèle
- Prédiction et insertion DB
- Clôture du run avec succès
============================================================
"""

import os
import pytest
import pandas as pd
from sqlalchemy import text
from backend.db import SessionLocal
from backend.models.pipeline_run import PipelineRun
from backend.scripts import run_pipeline


# ============================================================
# 🧩 Préparations et helpers
# ============================================================
@pytest.fixture(scope="module")
def db():
    """Session SQLAlchemy pour les tests."""
    session = SessionLocal()
    yield session
    session.close()


def get_last_pipeline_run(db):
    """Récupère le dernier PipelineRun inséré."""
    return db.query(PipelineRun).order_by(PipelineRun.id.desc()).first()


# ============================================================
# 🚀 TEST PRINCIPAL : pipeline nightly complet
# ============================================================
def test_pipeline_end_to_end(db, tmp_path):
    """
    Lance le pipeline nightly complet et vérifie :
      - qu’un PipelineRun est créé
      - qu’un CSV de prévisions est généré
      - que des entrées existent dans sales_forecasts et forecast_details
      - que le statut final est SUCCESS
    """
    # === 1️⃣ Lancer le pipeline ===
    print("\n🚀 Lancement du pipeline nightly (test end-to-end)...")
    run_pipeline.run_pipeline(pipeline_type="nightly", triggered_by="pytest")

    # === 2️⃣ Vérifier le PipelineRun créé ===
    last_run = get_last_pipeline_run(db)
    assert last_run is not None, "Aucun PipelineRun trouvé après exécution."
    assert last_run.status.lower() == "success", f"Statut attendu : success, obtenu : {last_run.status}"
    assert last_run.duration_seconds is not None, "La durée du run doit être renseignée."
    print(f"✅ PipelineRun créé : ID={last_run.id}, status={last_run.status}")

    # === 3️⃣ Vérifier qu’un fichier de prévision a été généré ===
    pred_dir = os.path.join("backend", "exports", "predictions")
    assert os.path.exists(pred_dir), f"Dossier des prédictions introuvable : {pred_dir}"

    pred_files = [
    f for f in os.listdir(pred_dir)
    if f.startswith("predictions_") and f.endswith(".csv")
    ]
    assert pred_files, f"Aucun fichier de prédictions trouvé dans {pred_dir}"

    latest_pred = sorted(pred_files)[-1]
    print(f"📄 Fichier de prédiction détecté : {latest_pred}")


    # === 4️⃣ Vérifier les tables Forecast ===
    result_forecast = db.execute(text("SELECT COUNT(*) FROM sales_forecasts")).scalar() or 0
    result_detail = db.execute(text("SELECT COUNT(*) FROM forecast_details")).scalar() or 0
    assert result_forecast > 0, "Aucune ligne insérée dans sales_forecasts."
    assert result_detail > 0, "Aucune ligne insérée dans forecast_details."
    print(f"💾 {result_forecast} SalesForecasts / {result_detail} ForecastDetails insérés.")

    # === 5️⃣ Vérifier la cohérence des timestamps ===
    assert last_run.ended_at is not None, "Le champ ended_at doit être renseigné."
    assert last_run.ended_at >= last_run.started_at, "ended_at doit être postérieur à started_at."

    print("✅ Test end-to-end du pipeline nightly réussi.")


# ============================================================
# ⚙️ TEST RAPIDE (fallback si pas de données)
# ============================================================
def test_pipeline_run_minimal(db):
    """Vérifie qu’un run minimal peut être créé sans erreur."""
    run = PipelineRun(
        run_type="manual",
        triggered_by="pytest",
        status="success"
    )
    db.add(run)
    db.commit()
    db.refresh(run)
    assert run.id is not None
    print(f"🧱 Run minimal créé avec ID={run.id}")
