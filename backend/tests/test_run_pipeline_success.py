#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
======================================================================
✅ Test : test_run_pipeline_success.py (Délice’Go v10.4 Stable)
----------------------------------------------------------------------
Vérifie l’exécution complète du pipeline :
 - préparation du dataset
 - entraînement du modèle
 - génération des prédictions
 - insertion SQL + rafraîchissement des dashboards

💡 S’assure que :
 - aucune exception n’est levée
 - le pipeline se termine avec un statut "SUCCESS"
 - les fichiers CSV et modèles sont bien générés
======================================================================
"""

import os
import pytest
from backend.db import SessionLocal
from backend.models import PipelineRun
from backend.scripts.run_pipeline import run_pipeline

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
EXPORT_DIR = os.path.join(BASE_DIR, "backend", "exports")
MODEL_DIR = os.path.join(BASE_DIR, "backend", "models", "ml")
PREDICT_DIR = os.path.join(EXPORT_DIR, "predictions")

# ============================================================
# 🧪 Tests de bout en bout du pipeline
# ============================================================
@pytest.mark.pipeline
def test_pipeline_executes_successfully(monkeypatch):
    """
    Exécute le pipeline complet et vérifie :
    - le statut du run final
    - l’existence des fichiers exportés
    """
    # 1️⃣ Exécuter le pipeline
    run_pipeline(run_type="test", debug=True)

    # 2️⃣ Vérifier que les fichiers de sortie existent
    dataset_files = [f for f in os.listdir(EXPORT_DIR) if f.startswith("dataset_sales_")]
    model_files = [f for f in os.listdir(MODEL_DIR) if f.startswith("xgb_model_")]
    pred_files = [f for f in os.listdir(PREDICT_DIR) if f.startswith("predictions_")]

    assert dataset_files, "❌ Aucun dataset généré"
    assert model_files, "❌ Aucun modèle sauvegardé"
    assert pred_files, "❌ Aucune prédiction générée"

    # 3️⃣ Vérifier que le dernier PipelineRun est en succès
    db = SessionLocal()
    last_run = db.query(PipelineRun).order_by(PipelineRun.id.desc()).first()
    db.close()

    assert last_run is not None, "❌ Aucun PipelineRun trouvé en base"
    assert last_run.status == "SUCCESS", f"❌ Pipeline échoué : {last_run.status}"
    assert last_run.duration_seconds > 0, "❌ Durée du pipeline non mesurée"

    print(f"✅ Test pipeline complet réussi (Run ID={last_run.id})")


# ============================================================
# 🧹 Nettoyage post-tests (optionnel)
# ============================================================
@pytest.fixture(scope="session", autouse=True)
def cleanup_old_exports():
    """Supprime les vieux fichiers de test après exécution."""
    yield
    for directory in [EXPORT_DIR, PREDICT_DIR, MODEL_DIR]:
        for f in os.listdir(directory):
            if "test" in f or f.endswith(".tmp"):
                try:
                    os.remove(os.path.join(directory, f))
                except Exception:
                    pass
