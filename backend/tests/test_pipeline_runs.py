# backend/tests/test_pipeline_runs.py
import os
import subprocess
import time
from sqlalchemy import text
from backend.db import SessionLocal


def test_pipeline_run_logged():
    """
    Vérifie que l'exécution du pipeline incrémental
    ajoute bien une entrée dans pipeline_runs et qu’elle est en succès.
    """

    # --- Connexion initiale ---
    db = SessionLocal()
    try:
        before_count = db.execute(text("SELECT COUNT(*) FROM pipeline_runs")).scalar()
        print(f"Avant exécution : {before_count} runs")

    finally:
        db.close()

    # --- Lancer le pipeline incrémental ---
    result = subprocess.run(
        ["bash", "run_incremental.sh"],
        cwd=os.path.dirname(__file__) + "/..",  # depuis backend/
        capture_output=True,
        text=True,
    )

    # Si échec, afficher stdout/stderr pour debug
    if result.returncode != 0:
        print("\n========== STDOUT ==========")
        print(result.stdout)
        print("========== STDERR ==========")
        print(result.stderr)
    assert result.returncode == 0, f"❌ Pipeline échoué : {result.stderr or result.stdout}"

    # --- Attendre commit MySQL ---
    time.sleep(2)

    # --- Recompter après exécution ---
    db = SessionLocal()
    try:
        after_count = db.execute(text("SELECT COUNT(*) FROM pipeline_runs")).scalar()
        print(f"Après exécution : {after_count} runs")

        assert after_count == before_count + 1, (
            f"Aucune nouvelle entrée dans pipeline_runs "
            f"(avant={before_count}, après={after_count})"
        )

        # --- Vérifier le statut du dernier run ---
        row = db.execute(
            text("SELECT status FROM pipeline_runs ORDER BY id DESC LIMIT 1")
        ).fetchone()

        assert row and row.status.upper() == "SUCCESS", (
            f"Le dernier run n'a pas le statut 'SUCCESS' (trouvé={row.status if row else None})"
        )

    finally:
        db.close()
