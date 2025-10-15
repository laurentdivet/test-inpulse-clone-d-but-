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
- Éviter tout doublon de classe (ex. PipelineRun / SupplierOrder)
- Servir de point d’import fiable pour Alembic, validate_schema.py
  et tous les scripts backend.
============================================================
"""

from backend.db import Base
from sqlalchemy.orm import configure_mappers

# ============================================================
# ⚙️ IMPORTS ORDONNÉS DES MODÈLES ORM
# ============================================================
# Chaque modèle est importé une seule fois depuis son module dédié.
# Cela garantit la stabilité d’Alembic et évite les conflits ORM.

# --- Utilisateurs & exécutions de pipeline ---
from backend.models.user import User
from backend.models.pipeline_run import PipelineRun  # ✅ modèle corrigé (run_type, log_path, etc.)

# --- Points de vente ---
from backend.models.store import Store

# --- Commandes, clients & ventes internes ---
from backend.models.customer import Customer  # ✅ modèle harmonisé (actif/inactif, total_spent, etc.)
from backend.models.orders import Order
from backend.models.order_items import OrderItem
from backend.models.sales import Sale

# --- Prévisions de ventes ---
try:
    from backend.models.sales_forecast import SalesForecast
    from backend.models.forecast_detail import ForecastDetail
except ImportError as e:
    print(f"⚠️ Import partiel des modèles de prévision : {e}")
    SalesForecast = None
    ForecastDetail = None

# --- Produits, recettes & stocks ---
from backend.models.ingredients import Ingredient
from backend.models.inventory_items import InventoryItem
from backend.models.recipes import Recipe
from backend.models.recipe_ingredients import RecipeIngredient
from backend.models.menu_item import MenuItem

# --- Fournisseurs & achats ---
from backend.models.supplier import Supplier
from backend.models.supplier_items import SupplierItem
from backend.models.supplier_order import SupplierOrder  # ✅ fichier corrigé (singulier)
from backend.models.purchase import Purchase

# --- Données météo ---
from backend.models.weather_data import WeatherData

# --- Monitoring & alertes ---
from backend.models.alert_log import AlertLog  # ✅ ajouté pour cohérence ORM avec SupplierOrder

# --- Espace client (API publique) ---
from backend.models.customer_order import CustomerOrder
from backend.models.customer_order_item import CustomerOrderItem
from backend.models.delivery_slot import DeliverySlot

# ============================================================
# 🔧 CONFIGURATION DES MAPPINGS ORM
# ============================================================
# configure_mappers() force SQLAlchemy à initialiser toutes les relations
# (utile si certaines dépendent d’un import tardif).
# Cela élimine les erreurs du type :
#   "reverse_property 'pipeline_run' ... does not reference mapper SupplierOrder"

configure_mappers()

# ============================================================
# 🧩 EXPORT GLOBAL DES MODÈLES
# ============================================================
# Chaque nom exporté doit correspondre à une classe ORM réelle.
# Cela permet un import unique et lisible depuis Alembic, scripts ou tests.

__all__ = [
    # Base
    "Base",
    # Utilisateurs & pipeline
    "User",
    "PipelineRun",
    # Points de vente
    "Store",
    # Commandes & ventes internes
    "Customer",
    "Order",
    "OrderItem",
    "Sale",
    # Prévisions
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
    # Monitoring & alertes
    "AlertLog",
    # Espace client (public)
    "CustomerOrder",
    "CustomerOrderItem",
    "DeliverySlot",
]
