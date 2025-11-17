#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🏪 Modèle : Store (Délice’Go v14.x Stable — ORM FIX)
------------------------------------------------------------
Point de vente physique ou laboratoire de production.
Compatible avec :
 - commandes internes
 - ventes
 - achats
 - inventaire
 - production
 - prévisions
 - e-commerce
============================================================
"""

from __future__ import annotations

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

# Base ORM unique du projet
from backend.core.database import Base


class Store(Base):
    """Représente un point de vente ou laboratoire Délice’Go."""

    __tablename__ = "stores"
    __module__ = "backend.models.store"

    __table_args__ = (
        sa.UniqueConstraint("code", name="uq_store_code"),
        sa.UniqueConstraint("name", name="uq_store_name"),
        sa.Index("ix_store_code", "code"),
        sa.Index("ix_store_name", "name"),
        {
            "mysql_engine": "InnoDB",
            "mysql_charset": "utf8mb4",
            "mysql_collate": "utf8mb4_unicode_ci",
        },
    )

    # ============================================================
    # IDENTITÉ
    # ============================================================

    id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        primary_key=True,
        autoincrement=True,
        comment="ID unique du point de vente",
    )

    code: Mapped[str] = mapped_column(
        sa.String(50, collation="utf8mb4_unicode_ci"),
        nullable=True,
        unique=True,
        index=True,
        comment="Code magasin (ex : STR001, LAB001)",
    )

    name: Mapped[str] = mapped_column(
        sa.String(100, collation="utf8mb4_unicode_ci"),
        nullable=False,
        unique=True,
        index=True,
        comment="Nom du magasin ou laboratoire",
    )

    store_type: Mapped[str | None] = mapped_column(
        sa.String(50, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Type : magasin / corner / laboratoire",
    )

    city: Mapped[str | None] = mapped_column(
        sa.String(100, collation="utf8mb4_unicode_ci"),
        nullable=True,
    )

    address: Mapped[str | None] = mapped_column(
        sa.String(255, collation="utf8mb4_unicode_ci"),
        nullable=True,
    )

    postal_code: Mapped[str | None] = mapped_column(
        sa.String(10, collation="utf8mb4_unicode_ci"),
        nullable=True,
    )

    is_active: Mapped[bool] = mapped_column(
        mysql.TINYINT(1),
        nullable=False,
        server_default=text("1"),
        comment="1 = actif, 0 = désactivé",
    )

    # ============================================================
    # HORODATAGE
    # ============================================================

    created_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime(),
        nullable=False,
        server_default=func.current_timestamp(),
    )

    updated_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime(),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
        onupdate=text("CURRENT_TIMESTAMP"),
    )

    # ============================================================
    # RELATIONS ORM
    # ============================================================

    # Commandes internes
    orders: Mapped[list["Order"]] = relationship(
        "Order",
        back_populates="store",
        lazy="selectin",
    )

    # Ventes
    sales: Mapped[list["Sale"]] = relationship(
        "Sale",
        back_populates="store",
        lazy="selectin",
    )

    # Inventaire
    inventory_items: Mapped[list["InventoryItem"]] = relationship(
        "InventoryItem",
        back_populates="store",
        lazy="selectin",
    )

    # Mouvements de stock — magasin source
    stock_movements_source: Mapped[list["StockMovement"]] = relationship(
        "StockMovement",
        foreign_keys="[StockMovement.source_store_id]",
        back_populates="source_store",
        lazy="selectin",
    )

    # Mouvements de stock — magasin destination
    stock_movements_dest: Mapped[list["StockMovement"]] = relationship(
        "StockMovement",
        foreign_keys="[StockMovement.destination_store_id]",
        back_populates="destination_store",
        lazy="selectin",
    )

    # Achats fournisseurs
    purchases: Mapped[list["Purchase"]] = relationship(
        "Purchase",
        back_populates="store",
        lazy="selectin",
    )

    # Commandes fournisseurs
    supplier_orders: Mapped[list["SupplierOrder"]] = relationship(
        "SupplierOrder",
        back_populates="store",
        lazy="selectin",
    )

    # Lots de production
    production_batches: Mapped[list["ProductionBatch"]] = relationship(
        "ProductionBatch",
        back_populates="store",
        lazy="selectin",
        cascade="all, delete-orphan",
    )

    # Prévisions agrégées
    forecasts: Mapped[list["SalesForecast"]] = relationship(
        "SalesForecast",
        back_populates="store",
        lazy="selectin",
        cascade="all, delete-orphan",
    )

    # Prévisions détaillées
    forecast_details: Mapped[list["ForecastDetail"]] = relationship(
        "ForecastDetail",
        back_populates="store",
        lazy="selectin",
    )

    # Commandes clients e-commerce
    customer_orders: Mapped[list["CustomerOrder"]] = relationship(
        "CustomerOrder",
        back_populates="store",
        lazy="selectin",
    )

    # Créneaux de livraison
    delivery_slots: Mapped[list["DeliverySlot"]] = relationship(
        "DeliverySlot",
        back_populates="store",
        lazy="selectin",
        cascade="all, delete-orphan",
    )

    # ============================================================
    # UTILITAIRES
    # ============================================================

    def as_dict(self) -> dict:
        return {
            "id": self.id,
            "code": self.code,
            "name": self.name,
            "store_type": self.store_type,
            "city": self.city,
            "address": self.address,
            "postal_code": self.postal_code,
            "is_active": bool(self.is_active),
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    def __repr__(self) -> str:
        return (
            f"<Store(id={self.id}, code='{self.code}', name='{self.name}', "
            f"type='{self.store_type}', city='{self.city}')>"
        )
