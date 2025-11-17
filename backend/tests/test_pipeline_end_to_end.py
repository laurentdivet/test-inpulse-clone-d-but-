#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🧪 Test d’intégration : PipelineRun → SalesForecast → ForecastDetail
------------------------------------------------------------
Corrigé ✅ (v11.0)
============================================================
"""

import os
import pytest
import sqlalchemy as sa
from datetime import date, timedelta
from sqlalchemy.orm import Session

from backend.db import Base, get_engine
from backend.models.pipeline_run import PipelineRun
from backend.models.sales_forecast import SalesForecast
from backend.models.forecast_detail import ForecastDetail
from backend.models.menu_item import MenuItem
from backend.models.store import Store


# ============================================================
# ⚙️ Setup base de test isolée et propre
# ============================================================

@pytest.fixture(scope="module", autouse=True)
def setup_database():
    test_db = os.getenv("DB_NAME_TEST", "inpulse_test")
    engine = get_engine(database=test_db)

    with engine.connect() as conn:
        # Supprimer les vues si elles existent
        for v in ["dashboard_forecasts_overview", "dashboard_suppliers_top5", "forecast_vs_actual_summary", "forecast_vs_actual_view"]:
            try:
                conn.execute(sa.text(f"DROP VIEW IF EXISTS {v}"))
                conn.commit()
            except Exception:
                pass

        Base.metadata.drop_all(engine, checkfirst=True)

    Base.metadata.create_all(engine, checkfirst=True)
    yield
    Base.metadata.drop_all(engine, checkfirst=True)


@pytest.fixture
def session():
    """Fournit une session SQLAlchemy fonctionnelle sur la base de test."""
    test_db = os.getenv("DB_NAME_TEST", "inpulse_test")
    engine = get_engine(database=test_db)
    with Session(engine) as s:
        yield s
        s.rollback()


# ============================================================
# 🧩 Test principal
# ============================================================

def test_pipeline_end_to_end(session: Session):
    """Vérifie la cohérence complète du pipeline ORM."""

    # 0️⃣ Données de référence
    store = Store(name="Magasin Test", city="Bergerac")
    menu_item = MenuItem(name="Sushi Mix", selling_price=12.5, cost_price=6.0)
    session.add_all([store, menu_item])
    session.commit()

    # 1️⃣ PipelineRun
    run = PipelineRun(run_type="nightly", status="running", triggered_by="pytest")
    session.add(run)
    session.commit()
    assert run.id is not None

    # 2️⃣ SalesForecast
    forecast = SalesForecast(
        pipeline_run_id=run.id,
        date=date.today(),
        predicted_qty=0.0,
        predicted_revenue=0.0,
        forecast_horizon=0,
    )
    session.add(forecast)
    session.commit()
    assert forecast.id is not None

    # 3️⃣ ForecastDetail (3 jours consécutifs)
    base_date = date.today()
    for i in range(3):
        fd = ForecastDetail(
            sales_forecast_id=forecast.id,
            store_id=store.id,
            menu_item_id=menu_item.id,
            forecast_date=base_date + timedelta(days=i),
            predicted_qty=10 + 2 * i,
            predicted_revenue=100 + 10 * i,
        )
        session.add(fd)
    session.commit()

    session.refresh(forecast)
    assert len(forecast.forecast_details) == 3

    # 4️⃣ Agrégation
    forecast.update_from_details()
    session.commit()

    assert forecast.predicted_qty == pytest.approx(36.0)
    assert forecast.predicted_revenue == pytest.approx(330.0)
    assert forecast.forecast_horizon == 3

    # 5️⃣ Sérialisation
    data = forecast.as_dict()
    assert "predicted_qty" in data
    assert data["pipeline_run_id"] == run.id

    print("\n✅ Test PipelineRun → SalesForecast → ForecastDetail → Agrégation OK")
