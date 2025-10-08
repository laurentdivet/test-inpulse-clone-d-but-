#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
Test : relation bidirectionnelle PipelineRun ↔ SalesForecast
------------------------------------------------------------
Ce test vérifie :
- la création d’un PipelineRun
- l’ajout de SalesForecast liés à ce run
- la lecture bidirectionnelle entre les deux modèles
============================================================
"""

import os
from datetime import date
from sqlalchemy.orm import Session
from backend.db import engine, Base, SessionLocal
from backend.models import PipelineRun, SalesForecast, MenuItem, Store


def main():
    print("🧪 Initialisation du test ORM PipelineRun ↔ SalesForecast...")

    # === Étape 1 : préparer la base ===
    Base.metadata.create_all(bind=engine)

    with SessionLocal() as db:
        # --- Créer un pipeline run ---
        run = PipelineRun(
            run_type="manual",
            status="RUNNING",
            triggered_by="test_script",
            message="Test ORM relation pipeline_forecast"
        )
        db.add(run)
        db.commit()
        db.refresh(run)

        print(f"✅ Run créé : {run}")

        # --- Créer un faux produit et un magasin ---
        menu_item = MenuItem(name="Sushi Mix", selling_price=12.5)
        store = Store(name="DéliceGo Paris", city="Athis-Mons")
        db.add_all([menu_item, store])
        db.commit()
        db.refresh(menu_item)
        db.refresh(store)

        # --- Créer des prévisions liées à ce run ---
        forecast1 = SalesForecast(
            menu_item_id=menu_item.id,
            store_id=store.id,
            date=date(2025, 10, 10),
            predicted_qty=120,
            predicted_revenue=1500.0,
            model_version="xgb_v1",
            pipeline_run_id=run.id,
        )

        forecast2 = SalesForecast(
            menu_item_id=menu_item.id,
            store_id=store.id,
            date=date(2025, 10, 11),
            predicted_qty=135,
            predicted_revenue=1620.0,
            model_version="xgb_v1",
            pipeline_run_id=run.id,
        )

        db.add_all([forecast1, forecast2])
        db.commit()

        print("✅ Prévisions liées créées.")

        # === Étape 2 : Vérifier la jointure côté PipelineRun ===
        run_with_forecasts = db.query(PipelineRun).filter_by(id=run.id).first()
        print(f"🔎 Nombre de prévisions liées à ce run : {len(run_with_forecasts.sales_forecasts)}")
        for f in run_with_forecasts.sales_forecasts:
            print(f"   → {f.date} | {f.predicted_qty} unités | modèle {f.model_version}")

        # === Étape 3 : Vérifier la relation inverse côté SalesForecast ===
        forecast_check = db.query(SalesForecast).filter_by(id=forecast1.id).first()
        print(f"\n🔄 Forecast lié au run : {forecast_check.pipeline_run_id} ({forecast_check.pipeline_run.run_type})")

        print("\n✅ Test terminé avec succès — ORM bidirectionnel opérationnel.")


if __name__ == "__main__":
    main()
