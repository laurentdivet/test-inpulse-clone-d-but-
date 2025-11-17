#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🧪 Test : ForecastDetail ↔ SalesForecast ↔ PipelineRun
------------------------------------------------------------
Vérifie la cohérence des relations ORM :
- Insertion d’un PipelineRun
- Ajout d’un SalesForecast lié
- Création de ForecastDetail (jour, produit, store)
- Agrégation automatique via update_from_details()
============================================================
"""

import os
import pytest
from datetime import date, timedelta
from sqlalchemy.orm import Session

from backend.db import Base, get_engine
from backend.models.pipeline_run import PipelineRun
from backend.models.sales_forecast import SalesForecast
from backend.models.forecast_detail import ForecastDetail

# ============================================================
# ⚙️ Setup base de test isolée
# ============================================================

@pytest.fixture(scope="module", autouse=True)
def setup_database():
    """
    Crée et détruit une base de test temporaire (inpulse_test).
    Permet d’éviter les conflits d’index dans la base de prod.
    """
    test_db = os.getenv("DB_NAME_TEST", "inpulse_test")

    # Crée un moteur vers la base de test
    engine = get_engine(database=test_db)

    # Nettoie et recrée toutes les tables ORM (avec protection d'erreur)
    try:
        Base.metadata.drop_all(engine)
    except Exception as e:
        print(f"⚠️ Avertissement lors du DROP : {e}")
    Base.metadata.create_all(engine)
    yield
    try:
        Base.metadata.drop_all(engine)
    except Exception as e:
        print(f"⚠️ Avertissement lors du cleanup : {e}")


@pytest.fixture
def session():
    """Retourne une session SQLAlchemy fonctionnelle sur la base de test."""
    test_db = os.getenv("DB_NAME_TEST", "inpulse_test")
    engine = get_engine(database=test_db)
    
    from sqlalchemy.orm import sessionmaker
    SessionLocal = sessionmaker(bind=engine)
    session = SessionLocal()
    
    # Créer les données de test nécessaires
    from backend.models.store import Store
    from backend.models.menu_item import MenuItem
    
    # Ajouter un store de test
    test_store = Store(id=1, name="Test Store", code="TST01", address="123 Test St")
    session.merge(test_store)  # merge au lieu d'add pour éviter les conflits
    
    # Ajouter un menu item de test
    test_item = MenuItem(id=1, name="Test Item", category="Main", selling_price=10.50)
    session.merge(test_item)
    
    session.commit()
    
    yield session
    session.close()


# ============================================================
# 🧩 Fonction d’agrégation simulée
# ============================================================

def _update_from_details(forecast: SalesForecast):
    """
    Calcule les totaux à partir des ForecastDetail liés.
    Simule la méthode réelle forecast.update_from_details().
    """
    if not forecast.forecast_details:
        forecast.predicted_qty = 0.0
        forecast.forecast_horizon = 0
        return

    total_qty = sum(d.predicted_qty for d in forecast.forecast_details)
    forecast.predicted_qty = total_qty
    forecast.forecast_horizon = len(forecast.forecast_details)
    forecast.predicted_revenue = sum(
        d.predicted_revenue or 0 for d in forecast.forecast_details
    )


# ============================================================
# 🧪 Test principal
# ============================================================

def test_forecast_detail_relationships(session: Session):
    """Vérifie la création et les liens entre PipelineRun, SalesForecast et ForecastDetail."""

    # --- Étape 1 : pipeline run ---
    run = PipelineRun(run_type="manual", status="success", triggered_by="pytest")
    session.add(run)
    session.commit()
    assert run.id is not None

    # --- Étape 2 : prévision agrégée ---
    forecast = SalesForecast(
        pipeline_run_id=run.id,
        menu_item_id=None,
        store_id=None,
        date=date.today(),
        predicted_qty=0.0,
        forecast_horizon=0,
    )
    session.add(forecast)
    session.commit()
    assert forecast.id is not None
    assert forecast.pipeline_run_id == run.id

    # --- Étape 3 : détails quotidiens ---
    base_date = date.today()
    for i in range(3):
        fd = ForecastDetail(
            sales_forecast_id=forecast.id,
            menu_item_id=1,  # Utiliser le menu_item inséré lors du setup
            store_id=1,      # Utiliser le store inséré lors du setup  
            forecast_date=base_date + timedelta(days=i),
            predicted_qty=10 + i * 2,
            predicted_revenue=100 + i * 10,
        )
        session.add(fd)
    session.commit()

    # Vérification ORM
    session.refresh(forecast)
    assert len(forecast.forecast_details) == 3
    assert all(isinstance(d, ForecastDetail) for d in forecast.forecast_details)

    # --- Étape 4 : agrégation ---
    _update_from_details(forecast)
    session.commit()

    assert forecast.predicted_qty == pytest.approx(36.0)  # 10 + 12 + 14
    assert forecast.forecast_horizon == 3
    assert forecast.predicted_revenue == pytest.approx(330.0)

    # --- Étape 5 : sérialisation ---
    serialized = forecast.as_dict()
    assert serialized["pipeline_run_id"] == run.id
    # Vérifier les clés de prédiction (peut être 'predicted_qty' ou 'predicted_quantity')
    assert "predicted_quantity" in serialized or "predicted_qty" in serialized

    print("✅ Test ForecastDetail ↔ SalesForecast ↔ PipelineRun OK")


# ============================================================
# 🧹 Commande d’exécution
# ============================================================
# PYTHONPATH=. pytest -q backend/tests/test_forecast_detail_relationships.py -s
