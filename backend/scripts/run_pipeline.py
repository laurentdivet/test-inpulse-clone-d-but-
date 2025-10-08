#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🚀 Script : run_pipeline.py
------------------------------------------------------------
Exécution complète du pipeline de prévision (Inpulse-AI Clone)

Étapes :
0️⃣  Audit ORM du schéma (Base.metadata → CSV + log pipeline)
1️⃣  Démarre un nouveau PipelineRun (logging & audit)
2️⃣  (Optionnel) Récupère la météo
3️⃣  Prépare les données de ventes (dataset)
4️⃣  Entraîne le modèle XGBoost
5️⃣  Génère les prévisions (SalesForecast + ForecastDetail)
6️⃣  Rafraîchit les vues SQL du dashboard
7️⃣  Termine le run et journalise la durée d’exécution

Usage :
    PYTHONPATH=. python3 backend/scripts/run_pipeline.py --type nightly --triggered_by cron

Variables d’environnement :
    PREDICT_INSERT_DB=true|false  → active l’insertion DB dans predict_sales
============================================================
"""

from __future__ import annotations
import os
import sys
import time
import csv
import argparse
import traceback
from datetime import datetime
from typing import Any, Optional, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import inspect
from dotenv import load_dotenv

# ============================================================
# ⚙️ Configuration de l'environnement
# ============================================================
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
PROJECT_ROOT = os.path.abspath(os.path.join(BACKEND_DIR, ".."))

for path in (BACKEND_DIR, PROJECT_ROOT):
    if path not in sys.path:
        sys.path.insert(0, path)

dotenv_backend = os.path.join(BACKEND_DIR, ".env")
dotenv_root = os.path.join(PROJECT_ROOT, ".env")
if os.path.exists(dotenv_backend):
    load_dotenv(dotenv_backend)
elif os.path.exists(dotenv_root):
    load_dotenv(dotenv_root)

# ============================================================
# 📦 Imports internes (robustes)
# ============================================================
try:
    from backend.db import SessionLocal, Base, engine
    from backend.services import pipeline_service
    from backend.scripts import prepare_dataset, train_model, predict_sales
except Exception as e:
    print(f"⚠️ Problème d'import principal : {e}")
    sys.exit(1)

# Import facultatif (non bloquant)
try:
    from backend.scripts import refresh_views
except Exception:
    refresh_views = None

try:
    from backend.scripts import fetch_weather
except Exception:
    fetch_weather = None

# ============================================================
# 🎚️ CLI Arguments
# ============================================================
def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Exécution complète du pipeline Inpulse-AI Clone.")
    parser.add_argument("--type", default="manual", help="Type de run : nightly | hourly | manual | refresh_views")
    parser.add_argument("--triggered_by", default="system", help="Déclencheur : cron, api, etc.")
    return parser.parse_args()

# ============================================================
# 🧠 Audit ORM
# ============================================================
def audit_orm_schema(db: Session, run_id: Optional[int] = None) -> bool:
    """Vérifie la cohérence ORM (FK, doublons, tables manquantes) et logue dans pipeline_runs."""
    print("\n🧠 Audit ORM du schéma SQLAlchemy...\n")

    insp = inspect(engine)
    results = []
    mapped_tables = list(Base.metadata.tables.keys())
    seen = set()

    for mapper in Base.registry.mappers:
        cls = mapper.class_
        table = mapper.local_table
        name = table.name

        if name in seen:
            results.append(["Duplicate Table", name, f"{cls.__name__} dupliquée"])
        seen.add(name)

        for fk in table.foreign_keys:
            if not insp.has_table(fk.column.table.name):
                results.append(["Invalid FK", name, str(fk)])

    db_tables = insp.get_table_names()
    for t in mapped_tables:
        if t not in db_tables:
            results.append(["Missing DB Table", t, "absente dans la base"])

    export_dir = os.path.join(BACKEND_DIR, "exports")
    os.makedirs(export_dir, exist_ok=True)
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    csv_path = os.path.join(export_dir, f"schema_audit_{timestamp}.csv")

    if results:
        with open(csv_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["Type", "Objet", "Détail"])
            writer.writerows(results)
        msg = f"⚠️ {len(results)} anomalies ORM détectées — rapport : {csv_path}"
        print(msg)
        if run_id:
            pipeline_service.log_run(db, run_id, msg)
            pipeline_service.attach_logfile(db, run_id, csv_path)
        return False

    msg = "✅ Audit ORM : aucune anomalie détectée."
    print(msg)
    if run_id:
        pipeline_service.log_run(db, run_id, msg)
    return True

# ============================================================
# 🔧 Helpers
# ============================================================
def _call_module_func(module: Any, candidates: list[str]) -> Any:
    """Appelle la première fonction valide trouvée dans un module."""
    for fn in candidates:
        func = getattr(module, fn, None)
        if callable(func):
            return func()
    raise RuntimeError(f"Aucune fonction valide trouvée dans {module.__name__} ({candidates})")

def _normalize_prepare_result(res: Any) -> Optional[str]:
    if isinstance(res, str): return res
    if isinstance(res, dict): return res.get("csv_path") or res.get("path")
    return None

def _normalize_train_result(res: Any) -> Optional[str]:
    if isinstance(res, str): return res
    if isinstance(res, dict): return res.get("model_path") or res.get("path")
    return None

def _normalize_predict_result(res: Any) -> Tuple[Optional[str], dict]:
    if isinstance(res, str): return res, {}
    if isinstance(res, dict): return res.get("csv_path"), res.get("upsert_summary", {})
    return None, {}

# ============================================================
# 🚀 Main Pipeline
# ============================================================
def main() -> None:
    args = parse_args()
    db: Session = SessionLocal()
    start_time = time.time()
    run = None

    print("\n🚀 Lancement du pipeline complet Inpulse-AI Clone")
    print("============================================================")
    print(f"🕒 Type de run       : {args.type}")
    print(f"👤 Déclenché par     : {args.triggered_by}")
    print(f"💾 Insert DB (env)   : {os.getenv('PREDICT_INSERT_DB', 'false')}")
    print("============================================================\n")

    try:
        # 1️⃣ Démarre un PipelineRun
        run = pipeline_service.start_run(db, run_type=args.type, triggered_by=args.triggered_by)
        pipeline_service.log_run(db, run.id, "🚀 Pipeline démarré.")

        # 0️⃣ Audit ORM
        if not audit_orm_schema(db, run.id):
            pipeline_service.end_run(db, run.id, success=False, message="Anomalies ORM détectées.")
            print("🚫 Pipeline interrompu — corrige les anomalies ORM avant de continuer.")
            return

        # 2️⃣ Météo
        pipeline_service.log_run(db, run.id, "🌤️ Étape 0 : récupération météo…")
        if fetch_weather:
            try:
                _call_module_func(fetch_weather, ["main", "fetch_weather"])
                pipeline_service.log_run(db, run.id, "✅ Données météo récupérées.")
            except Exception as e:
                pipeline_service.log_run(db, run.id, f"⚠️ Erreur météo non bloquante : {e}")
        else:
            pipeline_service.log_run(db, run.id, "ℹ️ Étape météo ignorée (module absent).")

        # 3️⃣ Dataset
        pipeline_service.log_run(db, run.id, "📦 Étape 1/4 : préparation du dataset…")
        prep_res = getattr(prepare_dataset, "main", None)
        dataset_path = _normalize_prepare_result(prep_res() if callable(prep_res) else prepare_dataset.prepare_data())
        if not dataset_path or not os.path.exists(dataset_path):
            raise RuntimeError("Échec préparation dataset : aucun fichier généré.")
        pipeline_service.log_run(db, run.id, f"✅ Dataset prêt : {dataset_path}")

        # 4️⃣ Modèle
        pipeline_service.log_run(db, run.id, "🤖 Étape 2/4 : entraînement du modèle XGBoost…")
        train_res = getattr(train_model, "main", None)
        model_path = _normalize_train_result(train_res(dataset_path) if callable(train_res) else train_model.train(dataset_path))
        if not model_path or not os.path.exists(model_path):
            raise RuntimeError("Échec entraînement modèle : fichier manquant.")
        pipeline_service.log_run(db, run.id, f"✅ Modèle sauvegardé : {model_path}")

        # 5️⃣ Prédictions
        pipeline_service.log_run(db, run.id, "📊 Étape 3/4 : génération des prévisions…")
        pred_func = getattr(predict_sales, "main", None)
        pred_res = pred_func(model_path=model_path) if callable(pred_func) else predict_sales.predict(model_path=model_path)
        pred_path, upsert_summary = _normalize_predict_result(pred_res)
        if not pred_path or not os.path.exists(pred_path):
            raise RuntimeError("Échec génération prévisions : aucun fichier valide.")
        pipeline_service.log_run(db, run.id, f"✅ Prévisions enregistrées : {pred_path}")
        if os.getenv("PREDICT_INSERT_DB", "false").lower() == "true" and upsert_summary:
            pipeline_service.log_run(db, run.id, f"🧾 Résumé insertion : {upsert_summary}")

        # 6️⃣ Rafraîchissement des vues SQL
        pipeline_service.log_run(db, run.id, "📈 Étape 4/4 : rafraîchissement des vues SQL…")
        if refresh_views:
            try:
                _call_module_func(refresh_views, ["main", "refresh_views"])
                pipeline_service.log_run(db, run.id, "✅ Vues SQL actualisées.")
            except Exception as e:
                pipeline_service.log_run(db, run.id, f"⚠️ Rafraîchissement échoué : {e}")
        else:
            pipeline_service.log_run(db, run.id, "ℹ️ Étape refresh ignorée (module absent).")

        # 7️⃣ Fin du run
        duration = round(time.time() - start_time, 2)
        pipeline_service.end_run(db, run.id, success=True, duration=duration, message="Pipeline terminé avec succès.")
        print(f"\n✅ Pipeline terminé avec succès en {duration:.2f}s.")
        print("🎯 Tous les modules exécutés sans erreur majeure.\n")

    except Exception as e:
        duration = round(time.time() - start_time, 2)
        err = traceback.format_exc()
        if run:
            pipeline_service.end_run(db, run.id, success=False, duration=duration, message=str(e))
        print(f"\n❌ Erreur critique durant le pipeline : {e}\n{err}")
        sys.exit(1)

    finally:
        db.close()
        print("🧹 Session SQLAlchemy fermée proprement.\n")

# ============================================================
# 🧪 Entrée CLI
# ============================================================
if __name__ == "__main__":
    main()
