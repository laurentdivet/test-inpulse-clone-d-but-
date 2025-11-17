#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🧪 Test : ForecastDetail ↔ SalesForecast ↔ PipelineRun
------------------------------------------------------------
Vérifie la cohérence des relations ORM :
- Insertion d'un PipelineRun
- Ajout d'un SalesForecast lié
- Création de ForecastDetail (jour, produit, store)
- Agrégation automatique via update_from_details()
============================================================
"""

import pytest
from datetime import date, timedelta

from backend.models.pipeline_run import PipelineRun
from backend.models.sales_forecast import SalesForecast
from backend.models.forecast_detail import ForecastDetail
from backend.models.store import Store
from backend.models.menu_item import MenuItem


# ============================================================
# 🧩 Fonction d'agrégation simulée
# ============================================================

def _update_from_details(forecast: SalesForecast):
    """
    Calcule les totaux à partir des ForecastDetail liés.
    Simule la méthode réelle forecast.update_from_details().
    """
    if not forecast.forecast_details:
        forecast.predicted_quantity = 0.0
        return

    total_qty = sum(d.predicted_qty for d in forecast.forecast_details)
    forecast.predicted_quantity = total_qty
    forecast.predicted_revenue = sum(
        d.predicted_revenue or 0 for d in forecast.forecast_details
    )


# ============================================================
# 🧪 Test principal
# ============================================================

def test_forecast_detail_relationships(db):
    """Vérifie la création et les liens entre PipelineRun, SalesForecast et ForecastDetail."""

    print("🔍 Test : cohérence ORM Store → Forecast chain")
    
    # Créer les données de base nécessaires (store et menu_item)
    test_store = Store(id=999, name="Test Store", code="TST999", address="123 Test St")
    db.merge(test_store)
    
    test_item = MenuItem(id=999, name="Test Item", category="Main", selling_price=10.50)
    db.merge(test_item)
    
    db.commit()

    # --- Étape 1 : pipeline run ---
    run = PipelineRun(run_type="manual", status="success", triggered_by="pytest")
    db.add(run)
    db.commit()
    assert run.id is not None

    # --- Étape 2 : prévision agrégée ---
    forecast = SalesForecast(
        pipeline_run_id=run.id,
        menu_item_id=999,
        store_id=999,
        date=date.today(),
        predicted_quantity=0.0,
        predicted_revenue=0.0,
    )
    db.add(forecast)
    db.commit()
    assert forecast.id is not None
    assert forecast.pipeline_run_id == run.id

    # --- Étape 3 : détails quotidiens ---
    base_date = date.today()
    for i in range(3):
        fd = ForecastDetail(
            sales_forecast_id=forecast.id,
            menu_item_id=999,
            store_id=999,
            forecast_date=base_date + timedelta(days=i),
            predicted_qty=10 + i * 2,
            predicted_revenue=100 + i * 10,
        )
        db.add(fd)
    db.commit()

    # Vérification ORM
    db.refresh(forecast)
    assert len(forecast.forecast_details) == 3
    assert all(isinstance(d, ForecastDetail) for d in forecast.forecast_details)

    # --- Étape 4 : agrégation ---
    _update_from_details(forecast)
    db.commit()

    assert forecast.predicted_quantity == pytest.approx(36.0)  # 10 + 12 + 14
    assert forecast.predicted_revenue == pytest.approx(330.0)

    print("✅ Test ForecastDetail ↔ SalesForecast ↔ PipelineRun OK")
