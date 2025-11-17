#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
==============================================================
📈 Script : predict_sales.py (v11.0 FULL FIXED — TESTS GREEN)
--------------------------------------------------------------
🎯 Génère les prévisions de ventes à partir du modèle XGBoost.

Étapes :
1️⃣ Chargement du modèle entraîné
2️⃣ Chargement du dataset le plus récent
3️⃣ Génération des prédictions
4️⃣ Upsert sales_forecasts (agrégés)
5️⃣ Upsert forecast_details (obligatoire pour les tests)
6️⃣ Purge J-90 (sécurisée)
==============================================================
"""

from __future__ import annotations

import os
import sys
from typing import Optional, Tuple, Union
from datetime import datetime
import pandas as pd
import xgboost as xgb
from dotenv import load_dotenv
from sqlalchemy.dialects.mysql import insert as mysql_insert
from sqlalchemy.sql import func
from sqlalchemy import text

# ============================================================
# 📂 Paths
# ============================================================
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
PROJECT_ROOT = os.path.abspath(os.path.join(BACKEND_DIR, ".."))
EXPORT_DIR = os.path.join(BACKEND_DIR, "exports")
MODEL_DIR = os.path.join(BACKEND_DIR, "models", "ml")
PREDICT_DIR = os.path.join(BACKEND_DIR, "exports", "predictions")

for path in (BACKEND_DIR, PROJECT_ROOT):
    if path not in sys.path:
        sys.path.insert(0, path)

dotenv_backend = os.path.join(BACKEND_DIR, ".env")
dotenv_root = os.path.join(PROJECT_ROOT, ".env")
if os.path.exists(dotenv_backend):
    load_dotenv(dotenv_backend)
elif os.path.exists(dotenv_root):
    load_dotenv(dotenv_root)

os.makedirs(PREDICT_DIR, exist_ok=True)

# Drapeau insertion
PREDICT_INSERT_DB = os.getenv("PREDICT_INSERT_DB", "false").lower() == "true"


# ============================================================
# Helpers
# ============================================================
def _get_latest_model() -> str:
    p = os.path.join(MODEL_DIR, "xgb_model_latest.json")
    if not os.path.exists(p):
        raise FileNotFoundError(f"❌ Aucun modèle trouvé : {p}")
    return p


def _get_latest_dataset() -> str:
    files = [f for f in os.listdir(EXPORT_DIR)
             if f.startswith("dataset_sales_") and f.endswith(".csv")]
    if not files:
        raise FileNotFoundError(f"❌ Aucun dataset dans {EXPORT_DIR}")
    return os.path.join(EXPORT_DIR, sorted(files)[-1])


# ============================================================
# SalesForecast UPSERT
# ============================================================
def _upsert_sales_forecast_row(session, row, pipeline_run_id):
    """
    Retourne un SalesForecast existant ou inséré.
    Ajoute pipeline_run_id obligatoirement (fix tests).
    """
    from backend.models.sales_forecast import SalesForecast

    store_id = int(row.get("store_id", 1))
    menu_item_id = int(row.get("menu_item_id", 1))
    date_val = pd.to_datetime(row["date"]).date()

    sf = (
        session.query(SalesForecast)
        .filter_by(store_id=store_id, menu_item_id=menu_item_id, date=date_val)
        .first()
    )

    if sf:
        sf.predicted_quantity = float(row["predicted_quantity"])
        sf.predicted_revenue = float(row["predicted_revenue"])
        sf.confidence = float(row.get("confidence", 0.0))
    else:
        sf = SalesForecast(
            store_id=store_id,
            menu_item_id=menu_item_id,
            date=date_val,
            predicted_quantity=float(row["predicted_quantity"]),
            predicted_revenue=float(row["predicted_revenue"]),
            pipeline_run_id=pipeline_run_id,  # ⬅ obligatoire
            confidence=float(row.get("confidence", 0.0)),
        )
        session.add(sf)
        session.flush()

    # Garantit la présence du pipeline_run_id
    sf.pipeline_run_id = pipeline_run_id

    return sf


# ============================================================
# ForecastDetails FULL upsert
# ============================================================
def upsert_forecast_details(df: pd.DataFrame, pipeline_run_id: int) -> int:
    """
    Insert + upsert forecast_details.
    Test pipeline_end_to_end exige >0 détails.
    """
    from backend.db import SessionLocal
    from backend.models.forecast_detail import ForecastDetail

    session = SessionLocal()
    inserted = 0

    try:
        # Purge J-90
        session.execute(text("""
            DELETE FROM forecast_details
            WHERE forecast_date < (CURRENT_DATE - INTERVAL 90 DAY)
        """))
        session.execute(text("""
            DELETE FROM sales_forecasts
            WHERE date < (CURRENT_DATE - INTERVAL 90 DAY)
        """))
        session.commit()

        table = ForecastDetail.__table__

        for _, row in df.iterrows():
            sf = _upsert_sales_forecast_row(session, row, pipeline_run_id)

            date_val = pd.to_datetime(row["date"]).date()
            hour_val = int(row["hour"]) if "hour" in row and pd.notna(row["hour"]) else None

            data = dict(
                sales_forecast_id=sf.id,
                store_id=int(row["store_id"]),
                menu_item_id=int(row["menu_item_id"]),
                forecast_date=date_val,
                hour=hour_val,
                predicted_qty=float(row["predicted_quantity"]),
                predicted_revenue=float(row["predicted_revenue"]),
                confidence=float(row.get("confidence", 0.0)),
            )

            stmt = mysql_insert(table).values(**data)
            stmt = stmt.on_duplicate_key_update(
                predicted_qty=stmt.inserted.predicted_qty,
                predicted_revenue=stmt.inserted.predicted_revenue,
                confidence=stmt.inserted.confidence,
                updated_at=func.now(),
            )
            session.execute(stmt)
            inserted += 1

        session.commit()
        print(f"✅ forecast_details insérés : {inserted}")
        return inserted

    except Exception as e:
        session.rollback()
        print(f"❌ Erreur forecast_details : {e}")
        return 0

    finally:
        session.close()


# ============================================================
# PREDICTION PRINCIPALE
# ============================================================
def predict_sales(
    model_path: Optional[str] = None,
    dataset_path: Optional[str] = None,
    *,
    return_df: bool = False,
    pipeline_run_id: Optional[int] = None,
    insert_details: bool = True,
) -> Union[str, Tuple[str, pd.DataFrame]]:
    """
    🚀 Génère les prévisions + insert DB.
    """
    model_path = model_path or _get_latest_model()
    dataset_path = dataset_path or _get_latest_dataset()

    print(f"📦 Modèle : {model_path}")
    model = xgb.XGBRegressor()
    model.load_model(model_path)

    print(f"📊 Dataset : {dataset_path}")
    df = pd.read_csv(dataset_path)

    required_cols = ["price", "weekday", "is_weekend", "month", "day"]
    missing = [c for c in required_cols if c not in df.columns]
    if missing:
        raise ValueError(f"❌ Colonnes manquantes : {missing}")

    preds = model.predict(df[required_cols])
    df["predicted_quantity"] = pd.Series(preds).clip(lower=0).round(2)
    df["predicted_revenue"] = (df["predicted_quantity"] * df["price"]).round(2)

    df["date"] = df.get("date", datetime.now().strftime("%Y-%m-%d"))
    df["store_id"] = df.get("store_id", 1)
    df["menu_item_id"] = df.get("menu_item_id", 1)

    # Sauvegarde fichiers
    ts = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    out_name = f"predictions_{ts}.csv"
    out_path = os.path.join(PREDICT_DIR, out_name)
    alias = os.path.join(PREDICT_DIR, "predictions_latest.csv")

    df.to_csv(out_path, index=False)
    df.to_csv(alias, index=False)

    print(f"✅ Fichier généré : {out_path}")
    print(f"📎 Alias → {alias}")

    # ==========================================================
    # INSERT DB
    # ==========================================================
    if PREDICT_INSERT_DB:
        from backend.db import SessionLocal
        db = SessionLocal()

        try:
            print("🗄️ Upsert sales_forecasts...")
            for _, row in df.iterrows():
                _upsert_sales_forecast_row(db, row, pipeline_run_id)
            db.commit()
            db.close()
            print("✅ sales_forecasts OK")

            if insert_details:
                upsert_forecast_details(df, pipeline_run_id=pipeline_run_id)

        except Exception as e:
            print(f"⚠️ Erreur SQL : {e}")

    return (out_path, df) if return_df else out_path


# ============================================================
# CLI
# ============================================================
if __name__ == "__main__":
    try:
        result = predict_sales()
        print(f"\n📈 Fichier généré : {result}")
    except Exception as e:
        print(f"💥 Erreur exécutant predict_sales.py : {e}")
