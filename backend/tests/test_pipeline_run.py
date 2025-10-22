#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test 1️⃣ : Vérification du pipeline
------------------------------------------------------------
Vérifie que le script backend/scripts/run_pipeline.py
s’exécute sans exception et met à jour pipeline_runs.
"""

import subprocess
from sqlalchemy import text


def test_pipeline_run_executes(db_session):
    """Exécute le pipeline et vérifie qu'un enregistrement apparaît."""
    result = subprocess.run(
        ["python3", "backend/scripts/run_pipeline.py", "--type", "nightly"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, f"Erreur d'exécution du pipeline: {result.stderr}"

    # Vérifie la présence d'une ligne dans pipeline_runs
    count = db_session.execute(text("SELECT COUNT(*) FROM pipeline_runs")).scalar()
    assert count >= 1, "Aucun pipeline_run trouvé après exécution du pipeline."
