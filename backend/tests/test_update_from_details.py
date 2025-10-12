#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🧪 Test unitaire : SalesForecast.update_from_details()
------------------------------------------------------------
Vérifie que la méthode d’agrégation interne calcule
correctement les totaux à partir des ForecastDetail liés.

Ce test ne nécessite pas de base de données :
il utilise des objets Python purs pour vérifier la logique.
============================================================
"""

import pytest
from datetime import date, timedelta
from backend.models.sales_forecast import SalesForecast


# === Mock léger du ForecastDetail ===========================================

class MockForecastDetail:
    """Simule un enregistrement ForecastDetail minimal."""
    def __init__(self, qty, revenue=None):
        self.predicted_qty = qty
        self.predicted_revenue = revenue


# === Tests ==================================================================

def test_update_from_details_with_values():
    """Cas normal : 3 détails avec quantités et revenus valides."""
    forecast = SalesForecast(predicted_qty=0.0, predicted_revenue=0.0, forecast_horizon=0)
    forecast.forecast_details = [
        MockForecastDetail(10, 100),
        MockForecastDetail(12, 110),
        MockForecastDetail(14, 120),
    ]

    forecast.update_from_details()

    assert forecast.predicted_qty == pytest.approx(36.0)
    assert forecast.predicted_revenue == pytest.approx(330.0)
    assert forecast.forecast_horizon == 3


def test_update_from_details_with_missing_values():
    """Cas partiel : certains détails ont des valeurs None."""
    forecast = SalesForecast(predicted_qty=0.0, predicted_revenue=0.0, forecast_horizon=0)
    forecast.forecast_details = [
        MockForecastDetail(8, 90),
        MockForecastDetail(None, None),
        MockForecastDetail(12, 100),
    ]

    forecast.update_from_details()

    assert forecast.predicted_qty == pytest.approx(20.0)
    assert forecast.predicted_revenue == pytest.approx(190.0)
    assert forecast.forecast_horizon == 3


def test_update_from_details_with_empty_list():
    """Cas vide : aucun détail lié."""
    forecast = SalesForecast(predicted_qty=123.0, predicted_revenue=456.0, forecast_horizon=7)
    forecast.forecast_details = []

    forecast.update_from_details()

    assert forecast.predicted_qty == 0.0
    assert forecast.predicted_revenue == 0.0
    assert forecast.forecast_horizon == 0


# ============================================================
# 🧹 Commande d’exécution
# ============================================================
# PYTHONPATH=. pytest -q backend/tests/test_update_from_details.py -s
