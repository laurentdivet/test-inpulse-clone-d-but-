#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📦 Centralisation des modèles SQLAlchemy
------------------------------------------------------------
Ce module centralise tous les modèles du projet Inpulse-AI Clone.

Fonctionnalités :
- Import unique de Base (depuis backend.db)
- Chargement garanti des modèles (pour Alembic et SQLAlchemy)
- Évite les erreurs de type "NoReferencedTableError"
============================================================
"""

from backend.db import Base

# ============================================================
# 🏬 Points de vente
# ============================================================
from backend.models.store import Store  # Vitrines / magasins

# ============================================================
# 🧑‍💼 Utilisateurs & pipeline
# ============================================================
from backend.models.user import User
from backend.models.pipeline_run import PipelineRun

# ============================================================
# 🧾 Commandes, clients et ventes
# ============================================================
from backend.models.customer import Customer
from backend.models.orders import Order
from backend.models.order_items import OrderItem
from backend.models.sales import Sale
from backend.models.sales_forecast import SalesForecast
from backend.models.forecast_details import ForecastDetail

# ============================================================
# 🧂 Produits, recettes et stocks
# ============================================================
from backend.models.ingredients import Ingredient
from backend.models.inventory_items import InventoryItem
from backend.models.recipes import Recipe
from backend.models.recipe_ingredients import RecipeIngredient
from backend.models.menu_item import MenuItem

# ============================================================
# 🏗️ Fournisseurs et achats
# ============================================================
from backend.models.suppliers import Supplier
from backend.models.supplier_orders import SupplierOrder
from backend.models.supplier_items import SupplierItem
from backend.models.purchase import Purchase

# ============================================================
# 📊 Exports publics pour Alembic & autres modules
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
    "SupplierOrder",
    "SupplierItem",
    "Purchase",
]
