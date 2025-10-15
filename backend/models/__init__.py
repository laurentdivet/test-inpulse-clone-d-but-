#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📦 backend/models/__init__.py  (Délice’Go v10.3 Stable ✅)
------------------------------------------------------------
Centralisation et enregistrement des modèles SQLAlchemy
pour le backend Délice’Go (ex Inpulse-AI Clone).

🎯 Objectifs :
 - Charger tous les modèles ORM dans un registre unique (Base.metadata)
 - Éviter les doublons et les imports circulaires
 - Servir de point d’entrée fiable pour :
    • Alembic (migrations)
    • validate_schema.py
    • scripts de pipeline, dashboards et API
============================================================
"""

from backend.db import Base
from sqlalchemy.orm import configure_mappers

# ============================================================
# ⚙️ IMPORTS STRUCTURÉS ET ORDONNÉS
# ============================================================

# --- Utilisateurs & pipeline ---
from backend.models.user import User
from backend.models.pipeline_run import PipelineRun

# --- Points de vente ---
from backend.models.store import Store

# --- Clients, commandes internes & ventes ---
from backend.models.customer import Customer
from backend.models.order import Order
from backend.models.order_item import OrderItem
from backend.models.sale import Sale

# --- Prévisions de ventes (prévisions & détails) ---
try:
    from backend.models.sales_forecast import SalesForecast
    from backend.models.forecast_detail import ForecastDetail
except ImportError as e:
    print(f"⚠️ [models.__init__] Import partiel des modèles de prévision ignoré : {e}")
    SalesForecast = None
    ForecastDetail = None

# --- Produits, recettes & ingrédients ---
from backend.models.ingredient import Ingredient
from backend.models.menu_item import MenuItem
from backend.models.recipe import Recipe
from backend.models.recipe_ingredient import RecipeIngredient

# --- Inventaire & production ---
from backend.models.inventory_item import InventoryItem
from backend.models.stock_movement import StockMovement
from backend.models.inventory_audit_log import InventoryAuditLog
from backend.models.production import ProductionBatch, BOM, BOMItem

# --- Fournisseurs & achats ---
from backend.models.supplier import Supplier
from backend.models.supplier_item import SupplierItem
from backend.models.supplier_order import SupplierOrder
from backend.models.purchase import Purchase

# --- Données météo ---
from backend.models.weather_data import WeatherData

# --- Monitoring & alertes ---
from backend.models.alert_log import AlertLog

# --- Espace client (API publique / e-commerce) ---
from backend.models.customer_order import CustomerOrder
from backend.models.customer_order_item import CustomerOrderItem
from backend.models.delivery_slot import DeliverySlot


# ============================================================
# 🔧 FINALISATION DES MAPPINGS ORM
# ============================================================
# Important pour stabiliser toutes les relations inter-modèles avant utilisation
configure_mappers()


# ============================================================
# 🧩 EXPORT GLOBAL DES MODÈLES
# ============================================================
__all__ = [
    # Base
    "Base",

    # Utilisateurs & pipeline
    "User",
    "PipelineRun",

    # Points de vente
    "Store",

    # Clients, commandes internes & ventes
    "Customer",
    "Order",
    "OrderItem",
    "Sale",

    # Prévisions (facultatives si module désactivé)
    "SalesForecast",
    "ForecastDetail",

    # Produits & recettes
    "Ingredient",
    "MenuItem",
    "Recipe",
    "RecipeIngredient",

    # Inventaire & production
    "InventoryItem",
    "StockMovement",
    "InventoryAuditLog",
    "ProductionBatch",
    "BOM",
    "BOMItem",

    # Fournisseurs & achats
    "Supplier",
    "SupplierItem",
    "SupplierOrder",
    "Purchase",

    # Données météo
    "WeatherData",

    # Monitoring & alertes
    "AlertLog",

    # Espace client
    "CustomerOrder",
    "CustomerOrderItem",
    "DeliverySlot",
]
