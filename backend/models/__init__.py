#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Chargement centralisé de tous les modèles ORM – Délice’Go v14.x Stable

Objectifs :
 - Assurer que tous les modèles sont visibles par Alembic
 - Garantir une seule Base SQLAlchemy
 - Éviter tout import circulaire
 - Ne PAS charger les vues SQL (elles ne doivent jamais être des modèles ORM)
"""

from __future__ import annotations
import logging
from sqlalchemy.orm import configure_mappers

# ⚠️ La seule source valide pour Base
from backend.core.database import Base

logger = logging.getLogger(__name__)

# ============================================================
# STORES
# ============================================================
from backend.models.store import Store

# ============================================================
# UTILISATEURS / PIPELINE
# ============================================================
from backend.models.user import User
from backend.models.pipeline_run import PipelineRun

# ============================================================
# INVENTAIRE
# ============================================================
from backend.models.inventory_item import InventoryItem
from backend.models.inventory_audit_log import InventoryAuditLog
from backend.models.stock_movement import StockMovement

# ============================================================
# FOURNISSEURS & ACHATS
# ============================================================
from backend.models.supplier import Supplier
from backend.models.supplier_item import SupplierItem
from backend.models.supplier_order import SupplierOrder
from backend.models.reception_detail import ReceptionDetail
from backend.models.purchase import Purchase

# ============================================================
# PRODUITS / INGREDIENTS / RECETTES
# ============================================================
from backend.models.menu_item import MenuItem
from backend.models.ingredient import Ingredient
from backend.models.recipe import Recipe
from backend.models.recipe_ingredient import RecipeIngredient

# ============================================================
# PRODUCTION / BOM
# ============================================================
from backend.models.production_batch import ProductionBatch
from backend.models.bom import BOM
from backend.models.bom_item import BOMItem

# ============================================================
# COMMANDES (internes + externes)
# ============================================================
from backend.models.customer import Customer
from backend.models.order import Order
from backend.models.order_item import OrderItem
from backend.models.sale import Sale
from backend.models.customer_order import CustomerOrder
from backend.models.customer_order_item import CustomerOrderItem

# ============================================================
# LIVRAISONS
# ============================================================
from backend.models.delivery_slot import DeliverySlot

# ============================================================
# PRÉVISIONS
# ============================================================
from backend.models.sales_forecast import SalesForecast
from backend.models.forecast_detail import ForecastDetail

# ⚠️ IMPORTANT :
# Ces deux fichiers NE DOIVENT PAS être importés ici.
# Ce sont des vues SQL créées dans backend/sql/views/.
# Elles ne sont pas des tables ORM.
# Si tu les importes → Alembic casse, migrations vides.
#
# from backend.models.forecast_vs_actual_view import ForecastVsActualView
# from backend.models.forecast_vs_actual_summary import ForecastVsActualSummary

# ============================================================
# MÉTÉO
# ============================================================
from backend.models.weather_data import WeatherData

# ============================================================
# ALERTES
# ============================================================
from backend.models.alert_log import AlertLog

# ============================================================
# __all__ – Nécessaire pour les tests
# ============================================================
__all__ = [
    # Stores
    "Store",

    # Users / pipeline
    "User", "PipelineRun",

    # Inventory
    "InventoryItem", "InventoryAuditLog", "StockMovement",

    # Suppliers
    "Supplier", "SupplierItem", "SupplierOrder", "ReceptionDetail", "Purchase",

    # Menu & recipes
    "MenuItem", "Ingredient", "Recipe", "RecipeIngredient",

    # Production & BOM
    "ProductionBatch", "BOM", "BOMItem",

    # Orders
    "Customer", "Order", "OrderItem", "Sale",
    "CustomerOrder", "CustomerOrderItem",

    # Delivery
    "DeliverySlot",

    # Forecast
    "SalesForecast", "ForecastDetail",

    # Weather
    "WeatherData",

    # Alerts
    "AlertLog",
]

# ============================================================
# Finalisation des mappers – indispensable
# ============================================================
try:
    configure_mappers()
except Exception as e:
    logger.error(f"❌ Erreur lors du configure_mappers() : {e}")
    raise
