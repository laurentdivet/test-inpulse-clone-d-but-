#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🤖 Auto-Retrain Pipeline (hebdomadaire)
------------------------------------------------------------
1️⃣ Rafraîchit les données
2️⃣ Réentraîne le modèle XGBoost
3️⃣ Évalue et logge les performances
============================================================
"""

import os
import subprocess
from datetime import datetime

LOG_PATH = "/var/log/retrain.log"
PROJECT_DIR = "/opt/test_inpulse_clone"
PYTHON = f"{PROJECT_DIR}/venv/bin/python"

with open(LOG_PATH, "a") as log:
    log.write(f"\n\n=== 🚀 Auto-Retrain lancé : {datetime.utcnow()} ===\n")

    steps = [
        f"{PYTHON} {PROJECT_DIR}/backend/pipeline/prepare_dataset.py",
        f"{PYTHON} {PROJECT_DIR}/backend/pipeline/train_model.py",
        f"{PYTHON} {PROJECT_DIR}/backend/pipeline/predict_sales.py",
        f"{PYTHON} {PROJECT_DIR}/backend/pipeline/evaluate_model.py"
    ]

    for cmd in steps:
        log.write(f"\n▶️ {cmd}\n")
        subprocess.run(cmd, shell=True, stdout=log, stderr=log)

    log.write(f"\n✅ Pipeline terminé à {datetime.utcnow()}\n")
