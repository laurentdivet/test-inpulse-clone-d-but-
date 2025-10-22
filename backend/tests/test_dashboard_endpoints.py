#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
Tests API Dashboard - Inpulse-AI Clone (v1.0 stable)
------------------------------------------------------------
Valide tous les endpoints exposés par backend/api/routers/dashboard.py

Endpoints testés :
 - /api/dashboard/margins
 - /api/dashboard/products/top5
 - /api/dashboard/suppliers/top5
 - /api/dashboard/overview
 - /api/dashboard/trend
 - /api/dashboard/health
============================================================
"""

import pytest
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


# ============================================================
# 🔍 Vérifie la structure JSON commune
# ============================================================
def _check_response(resp, expected_keys: list[str]):
    """Vérifie que la réponse est valide et contient les clés attendues."""
    assert resp.status_code == 200, f"HTTP {resp.status_code} reçu : {resp.text}"
    data = resp.json()
    for key in expected_keys:
        assert key in data, f"Clé '{key}' manquante dans la réponse : {data}"
    return data


# ============================================================
# 1️⃣ Test : /api/dashboard/margins
# ============================================================
def test_dashboard_margins():
    resp = client.get("/api/dashboard/margins")
    data = _check_response(resp, ["count", "margins"])
    assert isinstance(data["margins"], list)
    if data["count"] > 0:
        first = data["margins"][0]
        assert "product_name" in first or "real_revenue" in first


# ============================================================
# 2️⃣ Test : /api/dashboard/products/top5
# ============================================================
def test_dashboard_products_top5():
    resp = client.get("/api/dashboard/products/top5")
    data = _check_response(resp, ["count", "products"])
    assert isinstance(data["products"], list)
    if data["count"] > 0:
        first = data["products"][0]
        # Adapter aux noms réels des champs : menu_item_name et total_predicted_revenue
        assert "menu_item_name" in first or "product_name" in first
        assert "total_predicted_revenue" in first or "total_sales" in first


# ============================================================
# 3️⃣ Test : /api/dashboard/suppliers/top5
# ============================================================
def test_dashboard_suppliers_top5():
    resp = client.get("/api/dashboard/suppliers/top5")
    data = _check_response(resp, ["count", "suppliers"])
    assert isinstance(data["suppliers"], list)
    if data["count"] > 0:
        first = data["suppliers"][0]
        assert "supplier_name" in first or "total_sales" in first


# ============================================================
# 4️⃣ Test : /api/dashboard/overview
# ============================================================
def test_dashboard_overview():
    resp = client.get("/api/dashboard/overview")
    if resp.status_code == 404:
        pytest.skip("Aucune donnée disponible dans la vue dashboard_totals.")
    data = _check_response(resp, ["total_sales", "total_margin", "margin_rate", "top_products"])
    assert isinstance(data["top_products"], list)
    for p in data["top_products"]:
        assert "product" in p and "sales" in p


# ============================================================
# 5️⃣ Test : /api/dashboard/trend
# ============================================================
def test_dashboard_trend():
    resp = client.get("/api/dashboard/trend")
    data = _check_response(resp, ["count", "trend"])
    assert isinstance(data["trend"], list)
    if data["count"] > 0:
        first = data["trend"][0]
        assert "forecast_date" in first
        assert "store_name" in first
        assert "predicted_revenue" in first


# ============================================================
# 6️⃣ Test : /api/dashboard/health
# ============================================================
def test_dashboard_health():
    resp = client.get("/api/dashboard/health")
    data = _check_response(resp, ["views_status"])
    assert isinstance(data["views_status"], dict)
    assert any("dashboard_" in k for k in data["views_status"].keys())

