import sys, os
import pytest

# S'assurer que backend/ est bien dans le PYTHONPATH
ROOT_DIR = os.path.dirname(os.path.dirname(__file__))
if ROOT_DIR not in sys.path:
    sys.path.append(ROOT_DIR)

import models


def test_models_init_all_symbols_exist():
    """
    Vérifie que tous les noms déclarés dans models.__all__ existent réellement
    dans le module models.
    """
    for symbol in models.__all__:
        assert hasattr(models, symbol), f"{symbol} est manquant dans models"


def test_models_import_direct():
    """
    Vérifie qu'on peut importer directement les classes depuis models
    comme depuis Inpulse.ai.
    """
    from backend.models import Supplier, MenuItem, SalesForecast

    # Vérification simple : les classes existent bien
    assert Supplier is not None
    assert MenuItem is not None
    assert SalesForecast is not None
