import pytest
import os
from sqlalchemy import text
from services.forecasting import forecast_sales


# La fixture ensure_xgb_model dans conftest.py (session scope, autouse)
# s'occupe déjà de créer le modèle avant tous les tests


def test_forecast_sales_returns_list(db):
    """forecast_sales doit retourner une liste de dicts non vide"""
    forecasts = forecast_sales(horizon=3)  # on limite à 3 jours pour test

    assert isinstance(forecasts, list), "Le résultat doit être une liste"
    assert len(forecasts) == 3, "Le forecast doit contenir 3 entrées"
    assert all(isinstance(f, dict) for f in forecasts), "Chaque prévision doit être un dict"
    assert all("date" in f and "predicted_sales" in f for f in forecasts), \
        "Chaque dict doit contenir 'date' et 'predicted_sales'"


def test_sales_forecasts_table_populated(db):
    """Vérifie que sales_forecasts est alimentée après forecast"""
    # On exécute une prévision
    forecast_sales(horizon=2)

    result = db.execute(text("SELECT COUNT(*) FROM sales_forecasts"))
    count = result.scalar()

    assert count >= 2, "La table sales_forecasts doit contenir au moins 2 lignes"
