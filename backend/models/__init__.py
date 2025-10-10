#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📦 backend.models.__init__.py
------------------------------------------------------------
Centralisation des modèles SQLAlchemy (Inpulse-AI Clone)

🎯 Objectifs :
- Charger tous les modèles ORM pour `Base.metadata.create_all()`
  et les migrations Alembic automatiques
- Éviter les erreurs du type :
  "NoReferencedTableError" ou "model not found"
- Offrir un point d’import unique pour l’ensemble du backend
============================================================
"""

from backend.db import Base

# ============================================================
# 🏬 Points de vente
# ============================================================
from backend.models.store import Store  # fichier : store.py

# ============================================================
# 👤 Utilisateurs & pipeline
# ============================================================
from backend.models.user import User
from backend.models.pipeline_run import PipelineRun

# ============================================================
# 🧾 Commandes, clients & ventes
# ============================================================
from backend.models.customer import Customer
from backend.models.orders import Order
from backend.models.order_items import OrderItem
from backend.models.sales import Sale
from backend.models.sales_forecast import SalesForecast
from backend.models.forecast_details import ForecastDetail

# ============================================================
# 🍽️ Produits, recettes & stocks
# ============================================================
from backend.models.ingredients import Ingredient
from backend.models.inventory_items import InventoryItem
from backend.models.recipes import Recipe
from backend.models.recipe_ingredients import RecipeIngredient
from backend.models.menu_item import MenuItem

# ============================================================
# 🏗️ Fournisseurs & achats
# ============================================================
from backend.models.suppliers import Supplier
from backend.models.supplier_items import SupplierItem
from backend.models.supplier_orders import SupplierOrder
from backend.models.purchase import Purchase

# ============================================================
# 🌦️ Données météo
# ============================================================
from backend.models.weather_data import WeatherData

# ============================================================
# 📊 Export public pour Alembic et ORM
# ============================================================
__all__ = [
    # --- Base ORM ---
    "Base",

    # --- Points de vente ---
    "Store",

    # --- Utilisateurs & pipeline ---
    "User",
    "PipelineRun",

    # --- Commandes & ventes ---
    "Customer",
    "Order",
    "OrderItem",
    "Sale",
    "SalesForecast",
    "ForecastDetail",

    # --- Produits & recettes ---
    "Ingredient",
    "InventoryItem",
    "Recipe",
    "RecipeIngredient",
    "MenuItem",

    # --- Fournisseurs & achats ---
    "Supplier",
    "SupplierItem",
    "SupplierOrder",
    "Purchase",

    # --- Données météo ---
    "WeatherData",
]
