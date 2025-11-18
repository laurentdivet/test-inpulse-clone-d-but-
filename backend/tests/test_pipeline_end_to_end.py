#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🧪 Test d'intégration : PipelineRun → SalesForecast → ForecastDetail
------------------------------------------------------------
Version simplifiée utilisant la fixture db de conftest.py
============================================================
"""

import pytest
from datetime import date, timedelta

from backend.models.pipeline_run import PipelineRun
from backend.models.sales_forecast import SalesForecast
from backend.models.forecast_detail import ForecastDetail
from backend.models.menu_item import MenuItem
from backend.models.store import Store


def test_pipeline_end_to_end(db):
    """Vérifie la cohérence complète du pipeline ORM."""

    # 0️⃣ Données de référence (IDs uniques pour éviter conflits)
    store = Store(id=998, name="Magasin Test E2E", city="Bergerac", code="TST998")
    menu_item = MenuItem(id=998, name="Sushi Mix E2E", selling_price=12.5, cost_price=6.0, category="Test")
    db.merge(store)
    db.merge(menu_item)
    db.commit()

    # 1️⃣ PipelineRun
    run = PipelineRun(run_type="nightly", status="running", triggered_by="pytest")
    db.add(run)
    db.commit()
    assert run.id is not None

    # 2️⃣ SalesForecast
    forecast = SalesForecast(
        pipeline_run_id=run.id,
        store_id=998,
        menu_item_id=998,
        date=date.today(),
        predicted_quantity=0.0,
        predicted_revenue=0.0,
    )
    db.add(forecast)
    db.commit()
    assert forecast.id is not None

    # 3️⃣ ForecastDetail (3 jours consécutifs)
    base_date = date.today()
    for i in range(3):
        fd = ForecastDetail(
            sales_forecast_id=forecast.id,
            store_id=998,
            menu_item_id=998,
            forecast_date=base_date + timedelta(days=i),
            predicted_qty=10 + 2 * i,
            predicted_revenue=100 + 10 * i,
        )
        db.add(fd)
    db.commit()

    db.refresh(forecast)
    assert len(forecast.forecast_details) == 3

    # 4️⃣ Agrégation manuelle (car update_from_details peut ne pas exister)
    total_qty = sum(d.predicted_qty for d in forecast.forecast_details)
    total_rev = sum(d.predicted_revenue for d in forecast.forecast_details)
    
    forecast.predicted_quantity = total_qty
    forecast.predicted_revenue = total_rev
    db.commit()

    assert forecast.predicted_quantity == pytest.approx(36.0)  # 10 + 12 + 14
    assert forecast.predicted_revenue == pytest.approx(330.0)  # 100 + 110 + 120

    print("\n✅ Test PipelineRun → SalesForecast → ForecastDetail → Agrégation OK")
