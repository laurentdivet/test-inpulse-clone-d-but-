#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🩺 Délice’Go – Health Check Script (v10.8.5)
------------------------------------------------------------
Contrôle de santé global avant chaque exécution du pipeline :
 - Connexion MySQL
 - Endpoint API /api/monitoring/health
 - Cohérence ORM ↔ MySQL
 - Journalisation dans backend/logs/healthcheck.log
 - Notification Slack (optionnelle)
============================================================
"""

import os
import sys
import logging
import importlib
import pkgutil
from datetime import datetime
import requests
from sqlalchemy import text

# ============================================================
# 🧱 Contexte projet & PYTHONPATH
# ============================================================
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from backend.db import engine, Base  # après ajout du path

# ============================================================
# 📁 Configuration & logs
# ============================================================
LOG_DIR = os.path.join("backend", "logs")
os.makedirs(LOG_DIR, exist_ok=True)
LOG_FILE = os.path.join(LOG_DIR, "healthcheck.log")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler(sys.stdout),
    ],
)
logger = logging.getLogger("healthcheck")
timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
logger.info(f"=== 🚦 HEALTH CHECK STARTED @ {timestamp} ===")

# ============================================================
# 🧠 Import des modèles ORM (remplit Base.metadata)
# ============================================================
try:
    import backend.models
    for _, module_name, _ in pkgutil.iter_modules(backend.models.__path__):
        importlib.import_module(f"backend.models.{module_name}")
    logger.info("🧩 Tous les modèles ORM importés avec succès.")
except Exception as e:
    logger.warning(f"⚠️ Impossible d'importer les modèles ORM : {e}")

# ============================================================
# 🧱 1. Vérif connexion MySQL
# ============================================================
try:
    with engine.connect() as conn:
        result = conn.execute(text("SELECT DATABASE()")).scalar()
        logger.info(f"✅ Connexion MySQL OK → Base active : {result}")
        db_ok = True
except Exception as e:
    logger.error(f"❌ Connexion MySQL échouée : {e}")
    db_ok = False

# ============================================================
# 🌐 2. Vérif endpoint /api/monitoring/health
# ============================================================
API_URL = os.getenv("API_URL", "http://127.0.0.1:8000/api/monitoring/health")
api_ok = False

try:
    response = requests.get(API_URL, timeout=5)
    if response.status_code == 200 and response.json().get("status") == "ok":
        logger.info(f"✅ Endpoint /api/monitoring/health OK → {response.json()}")
        api_ok = True
    else:
        logger.error(f"❌ Réponse inattendue sur {API_URL}: {response.text}")
except requests.ConnectionError:
    logger.warning(f"⚠️ Impossible de contacter l’API : FastAPI semble éteint ({API_URL})")
except Exception as e:
    logger.error(f"❌ Erreur d’appel API : {e}")

# ============================================================
# 🧩 3. Vérif cohérence ORM ↔ MySQL
# ============================================================
try:
    with engine.connect() as conn:
        db_tables = {
            row[0]
            for row in conn.execute(text("SHOW FULL TABLES WHERE Table_type = 'BASE TABLE';"))
        }

    orm_tables = set(Base.metadata.tables.keys())
    missing_in_db = orm_tables - db_tables
    extra_in_db = db_tables - orm_tables

    if missing_in_db:
        logger.error(f"❌ Tables ORM absentes en DB : {missing_in_db}")
        orm_ok = False
    else:
        logger.info(f"✅ Cohérence ORM ↔ MySQL OK ({len(orm_tables)} tables vérifiées)")
        if extra_in_db:
            logger.warning(f"⚠️ Tables SQL sans modèle ORM : {extra_in_db}")
        orm_ok = True
except Exception as e:
    logger.error(f"❌ Erreur lors de la vérif ORM ↔ MySQL : {e}")
    orm_ok = False

# ============================================================
# 📢 Notification Slack (optionnelle)
# ============================================================
SLACK_URL = os.getenv("HEALTHCHECK_WEBHOOK_URL")
if SLACK_URL:
    try:
        if all([db_ok, api_ok, orm_ok]):
            msg = f"✅ Délice’Go HealthCheck OK ({timestamp})\nBase: inpulse • ORM: OK • API: OK"
            color = "#36a64f"
        else:
            msg = f"❌ Délice’Go HealthCheck ÉCHEC ({timestamp})\nDB: {db_ok} • API: {api_ok} • ORM: {orm_ok}"
            color = "#ff0000"

        payload = {
            "attachments": [
                {
                    "fallback": msg,
                    "color": color,
                    "title": "🩺 Délice’Go HealthCheck",
                    "text": msg,
                }
            ]
        }
        requests.post(SLACK_URL, json=payload, timeout=5)
        logger.info("📤 Notification Slack envoyée.")
    except Exception as e:
        logger.warning(f"⚠️ Échec notification Slack : {e}")

# ============================================================
# 🏁 Résumé final
# ============================================================
if all([db_ok, api_ok, orm_ok]):
    logger.info("🎯 Tous les checks sont PASSÉS – Backend sain ✅")
    exit_code = 0
else:
    logger.error("💥 Un ou plusieurs checks ont échoué ❌")
    exit_code = 1

logger.info(f"=== 🩺 HEALTH CHECK FINISHED – code={exit_code} ===\n")
sys.exit(exit_code)
