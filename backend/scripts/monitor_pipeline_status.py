#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
==============================================================
📊 Script : monitor_pipeline_status.py
--------------------------------------------------------------
🎯 Génère un rapport de supervision sur les exécutions du pipeline
à partir de la table `pipeline_runs`.

Ce rapport inclut :
 - Dernière exécution par type (nightly, incremental, hourly…)
 - Statut et durée moyenne
 - Taux de succès global
 - Liste des 10 derniers runs

🧾 Résultat :
 - Sauvegarde JSON : backend/exports/pipeline_status_report.json
==============================================================
"""

import os
import sys
import json
import logging
from datetime import datetime
from sqlalchemy import text, create_engine
from sqlalchemy.exc import SQLAlchemyError
from dotenv import load_dotenv

# ============================================================
# ⚙️ Initialisation de l’environnement
# ============================================================

BASE_DIR = os.path.abspath(os.path.dirname(__file__))                  # backend/scripts
BACKEND_DIR = os.path.abspath(os.path.join(BASE_DIR, ".."))            # backend/
PROJECT_DIR = os.path.abspath(os.path.join(BACKEND_DIR, ".."))         # racine projet
EXPORT_DIR = os.path.join(BACKEND_DIR, "exports")
os.makedirs(EXPORT_DIR, exist_ok=True)

# Chargement du .env
for path in (
    os.path.join(BACKEND_DIR, ".env"),
    os.path.join(PROJECT_DIR, ".env"),
):
    if os.path.exists(path):
        load_dotenv(path)
        print(f"🔎 Variables d’environnement chargées depuis : {path}")
        break
else:
    print("⚠️  Aucun fichier .env trouvé — certaines variables peuvent manquer.")

DB_URL = os.getenv("DATABASE_URL")
if not DB_URL:
    print("❌ ERREUR : DATABASE_URL non défini dans le .env.")
    sys.exit(1)

# ============================================================
# 🧠 Configuration du logging
# ============================================================
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger("monitor_pipeline_status")

# ============================================================
# 🔗 Connexion MySQL
# ============================================================
try:
    engine = create_engine(DB_URL)
    conn = engine.connect()
    logger.info("✅ Connexion MySQL établie avec succès.")
except SQLAlchemyError as e:
    logger.error(f"❌ Échec de connexion MySQL : {e}")
    sys.exit(1)

# ============================================================
# 🧩 Requêtes SQL
# ============================================================
sql_summary = text("""
SELECT
    run_type,
    COUNT(*) AS total_runs,
    SUM(CASE WHEN status = 'SUCCESS' THEN 1 ELSE 0 END) AS success_count,
    SUM(CASE WHEN status = 'FAILED' THEN 1 ELSE 0 END) AS fail_count,
    ROUND(AVG(duration_seconds), 2) AS avg_duration,
    MAX(start_time) AS last_run_time,
    MAX(status) AS last_status
FROM pipeline_runs
GROUP BY run_type
ORDER BY run_type;
""")

sql_recent = text("""
SELECT
    id,
    run_type,
    status,
    triggered_by,
    start_time,
    end_time,
    duration_seconds,
    log_path
FROM pipeline_runs
ORDER BY id DESC
LIMIT 10;
""")

try:
    summary_rows = conn.execute(sql_summary).mappings().all()
    recent_rows = conn.execute(sql_recent).mappings().all()
except SQLAlchemyError as e:
    logger.error(f"❌ Erreur lors de l’exécution des requêtes SQL : {e}")
    conn.close()
    sys.exit(1)

# ============================================================
# 📊 Calcul des indicateurs globaux
# ============================================================
total = sum(r["total_runs"] or 0 for r in summary_rows)
success = sum(r["success_count"] or 0 for r in summary_rows)
fail = sum(r["fail_count"] or 0 for r in summary_rows)
success_rate = round((success / total) * 100, 2) if total else 0.0

report = {
    "generated_at": datetime.now().isoformat(),
    "global_stats": {
        "total_runs": total,
        "success": success,
        "failed": fail,
        "success_rate": success_rate,
    },
    "per_type": [dict(r) for r in summary_rows],
    "recent_runs": [dict(r) for r in recent_rows],
}

# ============================================================
# 💾 Sauvegarde du rapport JSON
# ============================================================
output_path = os.path.join(EXPORT_DIR, "pipeline_status_report.json")

try:
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    logger.info(f"📁 Rapport exporté avec succès : {output_path}")
    logger.info(f"✅ {len(summary_rows)} types de runs détectés — succès global {success_rate}%")
except Exception as e:
    logger.error(f"❌ Erreur lors de l’écriture du rapport JSON : {e}")
finally:
    conn.close()
    logger.info("🔒 Connexion MySQL fermée proprement.")
