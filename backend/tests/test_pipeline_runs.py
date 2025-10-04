# backend/tests/test_pipeline_runs.py
import os
import subprocess
import time
from sqlalchemy import text

def test_pipeline_run_logged(db):
    """
    Vérifie que l'exécution du pipeline incrémental
    ajoute bien une entrée dans pipeline_runs.
    """

    # Compter les entrées actuelles
    before_count = db.execute(text("SELECT COUNT(*) FROM pipeline_runs")).scalar()

    # Lancer le pipeline incrémental
    result = subprocess.run(
        ["./run_incremental.sh"],
        cwd=os.path.dirname(__file__) + "/..",  # exécuter depuis backend/
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, f"Pipeline échoué : {result.stderr}"

    # Petite pause pour s'assurer que l'entrée est écrite
    time.sleep(1)

    # Recompter les entrées
    after_count = db.execute(text("SELECT COUNT(*) FROM pipeline_runs")).scalar()

    # Vérification
    assert after_count == before_count + 1, \
        f"Aucune nouvelle entrée dans pipeline_runs (avant={before_count}, après={after_count})"

    # Vérifier que la dernière entrée est bien OK
    row = db.execute(text(
        "SELECT status FROM pipeline_runs ORDER BY id DESC LIMIT 1"
    )).fetchone()

    assert row and row.status == "OK", "Le dernier run n'a pas le statut OK"
