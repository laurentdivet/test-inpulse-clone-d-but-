"""
Test d'intégration complet du pipeline ML Inpulse-AI Clone.
Vérifie que le pipeline s'exécute correctement et que les prévisions
sont insérées en base de données.
"""

import os
import subprocess
import pytest
from sqlalchemy import text

BACKEND_DIR = os.path.join(os.path.dirname(__file__), "..")
SCRIPTS_DIR = os.path.join(BACKEND_DIR, "scripts")
EXPORTS_DIR = os.path.join(BACKEND_DIR, "exports")


@pytest.mark.integration
def test_pipeline_end_to_end(db_engine):
    """
    🔄 Teste l’exécution complète du pipeline via run_all.sh :
    - fetch_weather.py
    - prepare_dataset.py
    - train_model.py
    - predict_sales.py
    """

    run_all_path = os.path.join(BACKEND_DIR, "run_all.sh")
    assert os.path.exists(run_all_path), f"❌ Script manquant : {run_all_path}"

    # Lancer le pipeline complet
    result = subprocess.run(
        ["bash", run_all_path],
        cwd=BACKEND_DIR,
        capture_output=True,
        text=True,
    )

    # Debug si le script échoue
    if result.returncode != 0:
        print("\n--- STDOUT ---\n", result.stdout)
        print("\n--- STDERR ---\n", result.stderr)

    assert result.returncode == 0, "❌ Le pipeline complet a échoué à s’exécuter."

    # Vérifier la présence d’un dataset exporté
    dataset_files = [f for f in os.listdir(EXPORTS_DIR) if f.startswith("dataset_sales_")]
    assert dataset_files, "❌ Aucun dataset exporté trouvé dans exports/"

    # Vérifier l’insertion de prévisions dans la base
    with db_engine.connect() as conn:
        result = conn.execute(text("SELECT COUNT(*) FROM sales_forecasts"))
        count_forecasts = result.scalar()
        assert count_forecasts > 0, "❌ Aucune prévision de vente trouvée en base."

        result = conn.execute(text("SELECT COUNT(*) FROM forecast_details"))
        count_details = result.scalar()
        assert count_details > 0, "❌ Aucun détail de prévision trouvé en base."

    print(f"✅ Pipeline exécuté avec succès : {count_forecasts} prévisions, {count_details} détails.")
