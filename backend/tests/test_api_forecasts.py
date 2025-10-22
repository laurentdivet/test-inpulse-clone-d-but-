#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test 4️⃣ : Vérification de l'API FastAPI /forecasts
------------------------------------------------------------
Ce test lance une requête HTTP sur l'API FastAPI locale
et vérifie que l'endpoint /api/forecasts/ (ou /forecasts)
renvoie bien une réponse 200 et un contenu JSON cohérent.
"""

import pytest
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


@pytest.mark.db
def test_api_forecasts_endpoint():
    """
    Vérifie que l'API /forecasts (ou /api/forecasts/) répond correctement.
    """

    # On teste d'abord /api/forecasts/
    response = client.get("/api/forecasts/")
    if response.status_code == 404:
        # Si la route est différente (ex: /forecasts/), on retente
        response = client.get("/forecasts/")

    # --- Vérifications de base ---
    assert response.status_code == 200, f"❌ Statut HTTP inattendu: {response.status_code}"
    assert response.headers["content-type"].startswith("application/json"), "❌ Réponse non JSON"

    data = response.json()
    assert isinstance(data, (list, dict)), "❌ Format JSON inattendu (ni liste ni objet)"
    assert len(data) > 0, "❌ L'API ne renvoie aucune donnée (liste vide)"

    # --- Vérifications du contenu (selon format renvoyé) ---
    first = data[0] if isinstance(data, list) and data else data
    expected_keys = {"id", "menu_item_id", "store_id", "forecast_date", "predicted_quantity", "predicted_revenue"}

    missing = expected_keys - set(first.keys())
    assert not missing, f"❌ Clés manquantes dans la réponse: {missing}"

    print("✅ Endpoint /forecasts fonctionne et renvoie des données valides.")
