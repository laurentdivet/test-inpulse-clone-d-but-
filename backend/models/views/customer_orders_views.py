#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📊 ORM Views : Customer Orders (Délice’Go v10.8.4 FULL STABLE ✅)
------------------------------------------------------------
Expose les vues SQL suivantes sous forme de modèles SQLAlchemy :

  • view_customer_orders_summary   → Synthèse globale
  • view_customer_orders_by_store  → Répartition par magasin
  • view_customer_orders_by_item   → Répartition par produit
  • view_customer_orders_dashboard → Vue consolidée (totaux + best store + best item)

Ces vues sont en lecture seule (read-only) et alimentent :
  → le Dashboard interne "Customer Orders"
  → les exports CSV et les analyses de ventes
============================================================
"""

from __future__ import annotations

import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column
from backend.core.database import Base


# ============================================================
# 1️⃣ Vue : Synthèse globale des commandes clients
# ============================================================
class ViewCustomerOrdersSummary(Base):
    """
    Vue : view_customer_orders_summary
    ----------------------------------
    Fournit une synthèse agrégée des commandes clients :
      - Nombre total de commandes
      - Nombre total de clients uniques
      - Chiffre d’affaires total
      - Panier moyen
      - Dates extrêmes de commande
    """
    __tablename__ = "view_customer_orders_summary"
    __table_args__ = {"info": {"read_only": True}}

    total_orders: Mapped[int | None] = mapped_column(sa.Integer)
    total_customers: Mapped[int | None] = mapped_column(sa.Integer)
    total_revenue: Mapped[float | None] = mapped_column(sa.Float)
    avg_order_value: Mapped[float | None] = mapped_column(sa.Float)
    first_order_date: Mapped[sa.Date | None] = mapped_column(sa.Date)
    last_order_date: Mapped[sa.Date | None] = mapped_column(sa.Date)


# ============================================================
# 2️⃣ Vue : Commandes par magasin
# ============================================================
class ViewCustomerOrdersByStore(Base):
    """
    Vue : view_customer_orders_by_store
    -----------------------------------
    Regroupe les statistiques de commandes par point de vente :
      - Volume de commandes
      - Clients distincts
      - Chiffre d’affaires total
      - Panier moyen
      - Dates extrêmes
    """
    __tablename__ = "view_customer_orders_by_store"
    __table_args__ = (
        sa.Index("ix_vordersbystore_store_id", "store_id"),
        {"info": {"read_only": True}},
    )

    store_id: Mapped[int] = mapped_column(sa.Integer, primary_key=True)
    store_name: Mapped[str | None] = mapped_column(sa.String(255))
    total_orders: Mapped[int | None] = mapped_column(sa.Integer)
    unique_customers: Mapped[int | None] = mapped_column(sa.Integer)
    total_revenue: Mapped[float | None] = mapped_column(sa.Float)
    avg_order_value: Mapped[float | None] = mapped_column(sa.Float)
    first_order_date: Mapped[sa.Date | None] = mapped_column(sa.Date)
    last_order_date: Mapped[sa.Date | None] = mapped_column(sa.Date)


# ============================================================
# 3️⃣ Vue : Commandes par produit
# ============================================================
class ViewCustomerOrdersByItem(Base):
    """
    Vue : view_customer_orders_by_item
    ----------------------------------
    Fournit la répartition des ventes clients par produit :
      - Quantités totales vendues
      - Chiffre d’affaires total
      - Nombre de commandes & clients uniques
      - Dernière date de commande
    """
    __tablename__ = "view_customer_orders_by_item"
    __table_args__ = (
        sa.Index("ix_vordersbyitem_menu_item_id", "menu_item_id"),
        {"info": {"read_only": True}},
    )

    menu_item_id: Mapped[int] = mapped_column(sa.Integer, primary_key=True)
    menu_item_name: Mapped[str | None] = mapped_column(sa.String(255))
    category: Mapped[str | None] = mapped_column(sa.String(100))
    total_qty_sold: Mapped[int | None] = mapped_column(sa.Integer)
    total_revenue: Mapped[float | None] = mapped_column(sa.Float)
    total_orders: Mapped[int | None] = mapped_column(sa.Integer)
    unique_customers: Mapped[int | None] = mapped_column(sa.Integer)
    last_order_date: Mapped[sa.Date | None] = mapped_column(sa.Date)


# ============================================================
# 4️⃣ Vue : Dashboard consolidé (globale + best store + best item)
# ============================================================
class ViewCustomerOrdersDashboard(Base):
    """
    Vue : view_customer_orders_dashboard
    ------------------------------------
    Vue consolidée pour le dashboard global Délice’Go :
     - Totaux globaux
     - Meilleur magasin
     - Meilleur produit
    """
    __tablename__ = "view_customer_orders_dashboard"
    __table_args__ = {"info": {"read_only": True}}

    # --- Totaux globaux ---
    total_orders_global: Mapped[int | None] = mapped_column(sa.Integer)
    total_customers_global: Mapped[int | None] = mapped_column(sa.Integer)
    total_revenue_global: Mapped[float | None] = mapped_column(sa.Float)
    avg_order_value_global: Mapped[float | None] = mapped_column(sa.Float)
    first_order_date: Mapped[sa.Date | None] = mapped_column(sa.Date)
    last_order_date: Mapped[sa.Date | None] = mapped_column(sa.Date)

    # --- Best store ---
    best_store_id: Mapped[int | None] = mapped_column(sa.Integer)
    best_store_name: Mapped[str | None] = mapped_column(sa.String(255))
    best_store_revenue: Mapped[float | None] = mapped_column(sa.Float)
    best_store_orders: Mapped[int | None] = mapped_column(sa.Integer)
    best_store_aov: Mapped[float | None] = mapped_column(sa.Float)

    # --- Best item ---
    best_item_id: Mapped[int | None] = mapped_column(sa.Integer)
    best_item_name: Mapped[str | None] = mapped_column(sa.String(255))
    best_item_category: Mapped[str | None] = mapped_column(sa.String(100))
    best_item_revenue: Mapped[float | None] = mapped_column(sa.Float)
    best_item_qty: Mapped[int | None] = mapped_column(sa.Integer)
    best_item_orders: Mapped[int | None] = mapped_column(sa.Integer)


# ============================================================
# 🧩 Utilitaires
# ============================================================
def get_views_metadata() -> list[str]:
    """
    Retourne la liste des vues exposées par ce module.
    Utile pour la validation ou la synchronisation ORM ↔ SQL.
    """
    return [
        "view_customer_orders_summary",
        "view_customer_orders_by_store",
        "view_customer_orders_by_item",
        "view_customer_orders_dashboard",
    ]
