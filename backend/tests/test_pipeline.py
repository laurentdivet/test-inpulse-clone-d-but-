import os
import subprocess
import pytest
import pandas as pd
from sqlalchemy import text
from backend.db import SessionLocal


def test_pipeline_end_to_end(tmp_path):
    """
    Test d'intégration : lance le pipeline global (run_all.sh)
    et vérifie que :
      - Les vues sont recréées
      - Un CSV dataset est généré
      - Des prévisions sont insérées en base
    """

    # Exécuter le pipeline global
    result = subprocess.run(
        ["./run_all.sh"],
        cwd=os.path.dirname(__file__) + "/..",  # répertoire backend/
        capture_output=True,
        text=True,
    )

    # Debug en cas d'échec
    if result.returncode != 0:
        print("STDOUT:\n", result.stdout)
        print("STDERR:\n", result.stderr)
    assert result.returncode == 0, "Le pipeline global a échoué"

    # Vérifier qu'un fichier dataset est généré
    exports_dir = os.path.join("exports")
    csv_files = [f for f in os.listdir(exports_dir) if f.startswith("dataset_sales_")]
    assert csv_files, "Aucun dataset_sales_*.csv généré"

    # Charger le dernier dataset pour vérifier les colonnes
    latest_csv = os.path.join(exports_dir, sorted(csv_files)[-1])
    df = pd.read_csv(latest_csv)
    assert not df.empty, "Le dataset CSV est vide"
    assert "sales_date" in df.columns, "Colonne sales_date manquante"
    assert "total_quantity" in df.columns, "Colonne total_quantity manquante"

    # Vérifier que la table sales_forecasts contient bien des prévisions
    db = SessionLocal()
    try:
        result = db.execute(text("SELECT COUNT(*) FROM sales_forecasts"))
        count = result.scalar()
        assert count > 0, "La table sales_forecasts est vide après pipeline"
    finally:
        db.close()
