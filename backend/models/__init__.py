#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📦 Centralisation des modèles SQLAlchemy (harmonisé DB)
------------------------------------------------------------
Ce module centralise tous les modèles du projet Inpulse-AI Clone.

Objectifs :
- Chargement explicite de tous les modèles (pour Alembic & ORM)
- Évite les erreurs de type "NoReferencedTableError"
- Exporte `Base.metadata` pour les migrations automatiques
============================================================
"""

from backend.db import Base

# ============================================================
# 🏬 Points de vente
# ============================================================
from backend.models.store import Store  # ✅ fichier : store.py

# ============================================================
# 👤 Utilisateurs & pipeline
# ============================================================
from backend.models.user import User  # ✅ fichier : user.py
from backend.models.pipeline_run import PipelineRun  # ✅ fichier : pipeline_run.py

# ============================================================
# 🧾 Commandes, clients & ventes
# ============================================================
from backend.models.customer import Customer  # ✅ fichier : customer.py
from backend.models.orders import Order       # ✅ fichier : orders.py
from backend.models.order_items import OrderItem  # ✅ fichier : order_items.py
from backend.models.sales import Sale             # ✅ fichier : sales.py
from backend.models.sales_forecast import SalesForecast  # ✅ fichier : sales_forecast.py
from backend.models.forecast_details import ForecastDetail  # ✅ fichier : forecast_details.py

# ============================================================
# 🍽️ Produits, recettes & stocks
# ============================================================
from backend.models.ingredients import Ingredient          # ✅ fichier : ingredients.py
from backend.models.inventory_items import InventoryItem   # ✅ fichier : inventory_items.py
from backend.models.recipes import Recipe                  # ✅ fichier : recipes.py
from backend.models.recipe_ingredients import RecipeIngredient  # ✅ fichier : recipe_ingredients.py
from backend.models.menu_item import MenuItem              # ✅ fichier : menu_item.py

# ============================================================
# 🏗️ Fournisseurs & achats
# ============================================================
from backend.models.suppliers import Supplier              # ✅ fichier : suppliers.py
from backend.models.supplier_items import SupplierItem      # ✅ fichier : supplier_items.py
from backend.models.supplier_orders import SupplierOrder    # ✅ fichier : supplier_orders.py
from backend.models.purchase import Purchase                # ✅ fichier : purchase.py

# ============================================================
# 🌦 Données météo (OpenWeather)
# ============================================================
from backend.models.weather_data import WeatherData  # ✅ fichier : weather_data.py

# ============================================================
# 📊 Exports publics pour Alembic & ORM
# ============================================================
__all__ = [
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

    # --- Base pour Alembic ---
    "Base",
]
