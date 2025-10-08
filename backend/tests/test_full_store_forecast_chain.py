#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
Test : Chaînage ORM complet
------------------------------------------------------------
Vérifie la cohérence entre toutes les relations clés :
    Store → Order → Sale → SalesForecast → PipelineRun
============================================================
"""

import os
import sys
from datetime import datetime, timedelta
from sqlalchemy.orm import Session

# === S’assurer que backend/ est dans le PYTHONPATH ===
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from backend.db import engine, SessionLocal
from backend.models import Store, Order, Sale, SalesForecast, PipelineRun, MenuItem
from backend.utils.db_helpers import safe_create_or_replace  # ✅ import du helper

print("🔍 Test : cohérence ORM Store → Forecast chain")
print("📡 Connexion :", engine.url)


def main():
    db: Session = SessionLocal()

    try:
        # --- 1️⃣ Création du pipeline run ---
        run = safe_create_or_replace(
            db,
            PipelineRun,
            "message",
            "Test complet de la chaîne ORM",
            run_type="manual",
            status="RUNNING",
            triggered_by="test_chain",
        )
        print(f"✅ PipelineRun prêt (id={run.id})")

        # --- 2️⃣ Création / recréation du store ---
        store = safe_create_or_replace(
            db,
            Store,
            "name",
            "DéliceGo Paris Orly",
            city="Athis-Mons",
            address="123 Avenue de l’Aéroport",
            postal_code="91200",
            country="France",
            is_active=True,
        )

        # --- 3️⃣ Création / recréation d’un menu item ---
        menu_item = safe_create_or_replace(
            db,
            MenuItem,
            "name",
            "Poke Bowl Saumon",
            category="Poke",
            selling_price=12.5,
        )

        # --- 4️⃣ Création d’une commande liée au store ---
        order = Order(
            store_id=store.id,
            total_amount=25.0,
            status="completed",
            source_system="POS",
        )
        db.add(order)
        db.commit()
        db.refresh(order)
        print(f"🧾 Order créée (id={order.id}, store={order.store_id})")

        # --- 5️⃣ Création d’une vente liée à la commande ---
        sale = Sale(
            order_id=order.id,
            menu_item_id=menu_item.id,
            store_id=store.id,
            quantity=2,
            revenue=25.0,
            date=datetime.now().date(),
            source_system="test_script",
        )
        db.add(sale)
        db.commit()
        db.refresh(sale)
        print(f"💰 Sale enregistrée (id={sale.id}, order={sale.order_id})")

        # --- 6️⃣ Ajout d’une prévision liée ---
        forecast = SalesForecast(
            store_id=store.id,
            menu_item_id=menu_item.id,
            forecast_horizon=7,
            date=(datetime.now() + timedelta(days=7)).date(),
            predicted_qty=28.0,
            predicted_revenue=350.0,
            pipeline_run_id=run.id,
            model_version="xgb_v1",
        )
        db.add(forecast)
        db.commit()
        db.refresh(forecast)
        print(f"📈 Forecast ajoutée (id={forecast.id}, run_id={forecast.pipeline_run_id})")

        # --- 7️⃣ Validation ORM ---
        store_check = db.query(Store).filter(Store.id == store.id).first()
        print(f"\n🔎 Vérification ORM : Store {store_check.name}")
        print(f"➡️  Orders : {len(store_check.orders)}")
        print(f"➡️  Forecasts : {db.query(SalesForecast).filter_by(store_id=store.id).count()}")
        print(f"➡️  PipelineRun associé : {forecast.pipeline_run_id}")

        assert store_check.orders, "❌ Le store n’a aucune commande liée"
        assert forecast.pipeline_run is not None, "❌ La prévision n’est pas liée à un pipeline_run"

        print("\n✅ Test complet réussi : Chaînage ORM Store → Forecast validé.\n")

    except Exception as e:
        print("❌ Erreur pendant le test :", e)
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
