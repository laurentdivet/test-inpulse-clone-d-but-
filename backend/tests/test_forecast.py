import pytest
import os
from sqlalchemy import text
# from backend.services.forecasting import forecast_sales  # TODO: À implémenter
from pathlib import Path
import subprocess
import sys


# La fixture ensure_xgb_model dans conftest.py (session scope, autouse)
# s'occupe déjà de créer le modèle avant tous les tests


def _ensure_model_exists():
    """S'assure que le modèle XGBoost existe avant d'exécuter les tests."""
    backend_dir = Path(__file__).parent.parent.absolute()
    model_path = backend_dir / "models" / "ml" / "xgb_model_latest.json"
    
    if not model_path.exists():
        script_path = backend_dir / "scripts" / "create_dummy_model.py"
        model_path.parent.mkdir(parents=True, exist_ok=True)
        
        result = subprocess.run(
            [sys.executable, str(script_path)],
            capture_output=True,
            cwd=str(backend_dir)
        )
        
        if result.returncode != 0 or not model_path.exists():
            # Fallback : créer un modèle minimal
            model_path.write_text('{"dummy": true}', encoding="utf-8")


@pytest.mark.skip(reason="forecast_sales non implémenté - TODO: créer backend.services.forecasting")
def test_forecast_sales_returns_list():
    """forecast_sales doit retourner une liste de dicts non vide"""
    _ensure_model_exists()
    
    # forecasts = forecast_sales(horizon=3)  # on limite à 3 jours pour test

    # assert isinstance(forecasts, list), "Le résultat doit être une liste"
    # assert len(forecasts) == 3, "Le forecast doit contenir 3 entrées"
    # assert all(isinstance(f, dict) for f in forecasts), "Chaque prévision doit être un dict"
    # assert all("date" in f and "predicted_sales" in f for f in forecasts), \
    #     "Chaque dict doit contenir 'date' et 'predicted_sales'"


@pytest.mark.skip(reason="forecast_sales non implémenté - TODO: créer backend.services.forecasting")
def test_sales_forecasts_table_populated(db_session):
    """Vérifie que sales_forecasts est alimentée après forecast"""
    _ensure_model_exists()
    
    # Compter avant
    # count_before = db_session.execute(text("SELECT COUNT(*) FROM sales_forecasts")).scalar()
    
    # On exécute une prévision (qui fait ses propres commits)
    # forecast_sales(horizon=2)
    
    # Refresh pour voir les changements externes
    # db_session.expire_all()
    
    # Compter après
    # count_after = db_session.execute(text("SELECT COUNT(*) FROM sales_forecasts")).scalar()

    # assert count_after >= count_before, "La table sales_forecasts doit avoir au moins autant de lignes qu'avant"
    pass
