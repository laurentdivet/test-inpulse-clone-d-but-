#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📦 Centralisation des modèles SQLAlchemy
------------------------------------------------------------
Permet à Alembic, SQLAlchemy et au pipeline d’accéder
à toutes les tables du projet Inpulse-AI Clone.

⚙️ Fonctionnalités :
- Import unique de Base (depuis backend.db)
- Chargement garanti des modèles (évite les "ForwardRef")
- Protection contre les re-imports multiples
============================================================
"""

from backend.db import Base

# ============================================================
# 🛡️ Protection anti-double import (sécurité)
# ============================================================
if "_MODELS_IMPORTED" in globals():
    # Empêche tout rechargement circulaire
    raise RuntimeError("⚠️ Les modèles backend.models ont déjà été importés une première fois.")
else:
    _MODELS_IMPORTED = True

# ============================================================
# 🏬 Points de vente
# ============================================================
from .store import Store  # ✅ Nouveau modèle pour les vitrines / magasins

# ============================================================
# 🧑‍💼 Utilisateurs et pipeline
# ============================================================
from .user import User
from .pipeline_run import PipelineRun

# ============================================================
# 🧾 Commandes, clients et ventes
# ============================================================
from .customer import Customer
from .orders import Order
from .order_items import OrderItem
from .sales import Sale
from .sales_forecast import SalesForecast
from .forecast_details import ForecastDetail

# ============================================================
# 🧂 Produits, recettes et stocks
# ============================================================
from .ingredients import Ingredient
from .inventory_items import InventoryItem
from .recipes import Recipe
from .recipe_ingredients import RecipeIngredient
from .menu_item import MenuItem

# ============================================================
# 🏗️ Fournisseurs et achats
# ============================================================
from .suppliers import Supplier
from .supplier_orders import SupplierOrder
from .supplier_items import SupplierItem
from .purchase import Purchase

# ============================================================
# 📊 Exports pour Alembic & autres modules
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
