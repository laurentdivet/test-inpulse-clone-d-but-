#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📦 backend/models/__init__.py
------------------------------------------------------------
Centralisation et enregistrement des modèles SQLAlchemy
pour le backend Inpulse-AI Clone / Délice’Go.

🎯 Objectifs :
- Charger tous les modèles ORM dans un registre unique (Base.metadata)
- Éviter tout doublon de classe (notamment PipelineRun)
- Servir de point d’import fiable pour Alembic et les scripts backend
============================================================
"""

from backend.db import Base

# ============================================================
# ⚙️ Import explicite et ordonné des modèles ORM
# ============================================================
# Chaque modèle est importé depuis son module dédié.
# Cela garantit un seul enregistrement par classe ORM
# et assure un comportement prévisible pour Alembic.

# --- Utilisateurs & exécutions de pipeline ---
from backend.models.user import User
from backend.models.pipeline_run import PipelineRun  # ✅ modèle corrigé (run_type, ended_at, etc.)

# --- Points de vente ---
from backend.models.store import Store

# --- Commandes, clients & ventes ---
from backend.models.customer import Customer
from backend.models.orders import Order
from backend.models.order_items import OrderItem
from backend.models.sales import Sale
from backend.models.sales_forecast import SalesForecast
from backend.models.forecast_details import ForecastDetail

# --- Produits, recettes & stocks ---
from backend.models.ingredients import Ingredient
from backend.models.inventory_items import InventoryItem
from backend.models.recipes import Recipe
from backend.models.recipe_ingredients import RecipeIngredient
from backend.models.menu_item import MenuItem

# --- Fournisseurs & achats ---
from backend.models.suppliers import Supplier
from backend.models.supplier_items import SupplierItem
from backend.models.supplier_orders import SupplierOrder
from backend.models.purchase import Purchase

# --- Données météo ---
from backend.models.weather_data import WeatherData


# ============================================================
# 🧩 Registre global exporté
# ============================================================
# Ce tableau permet :
# - à Alembic d’accéder à toutes les tables
# - aux scripts de manipulation (seed, pipeline, tests)
#   d’importer directement les modèles centralisés.
# ============================================================

__all__ = [
    "Base",
    # Utilisateurs & pipeline
    "User",
    "PipelineRun",
    # Points de vente
    "Store",
    # Commandes & ventes
    "Customer",
    "Order",
    "OrderItem",
    "Sale",
    "SalesForecast",
    "ForecastDetail",
    # Produits & recettes
    "Ingredient",
    "InventoryItem",
    "Recipe",
    "RecipeIngredient",
    "MenuItem",
    # Fournisseurs & achats
    "Supplier",
    "SupplierItem",
    "SupplierOrder",
    "Purchase",
    # Données météo
    "WeatherData",
]
