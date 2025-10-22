#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📦 backend/models/__init__.py  (Délice’Go v11.0 Stable ✅)
------------------------------------------------------------
Centralisation et enregistrement des modèles SQLAlchemy
pour le backend Délice’Go (ex Inpulse-AI Clone).

🎯 Objectifs :
 - Charger tous les modèles ORM dans un registre unique (Base.metadata)
 - Éviter les doublons et les imports circulaires
 - Servir de point d’entrée fiable pour :
    • Alembic (migrations)
    • validate_schema.py
    • scripts du pipeline, dashboards et API REST
------------------------------------------------------------
Nouveautés v11.0 :
 - Ajout des vues analytiques :
     • ForecastVsActualView
     • ForecastVsActualSummary
============================================================
"""

from __future__ import annotations
import logging
from sqlalchemy.orm import configure_mappers
from backend.db import Base

logger = logging.getLogger(__name__)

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
    logger.warning(f"⚠️ Import partiel des modèles de prévision ignoré : {e}")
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

# --- Vues analytiques (lecture seule, SQL Views) ---
from backend.models.forecast_vs_actual_view import ForecastVsActualView
from backend.models.forecast_vs_actual_summary import ForecastVsActualSummary


# ============================================================
# 🔧 FINALISATION DES MAPPINGS ORM
# ============================================================
# Important : doit être exécuté après TOUS les imports ORM
try:
    configure_mappers()
    logger.info("✅ Mappings ORM finalisés avec succès.")
except Exception as e:
    logger.warning(f"⚠️ Erreur lors de la configuration des mappers : {e}")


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

    # Vues analytiques (lecture seule)
    "ForecastVsActualView",
    "ForecastVsActualSummary",
]
