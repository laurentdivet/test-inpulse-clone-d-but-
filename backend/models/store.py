#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🏪 Modèle : Store (Délice’Go v10.3 Stable ✅)
------------------------------------------------------------
Représente un point de vente physique (magasin, corner,
ou laboratoire de production).

Chaque store est lié à :
 - des ventes (Sale)
 - des commandes internes (Order)
 - des commandes clients web (CustomerOrder)
 - des achats fournisseurs (Purchase)
 - des commandes fournisseurs (SupplierOrder)
 - des stocks (InventoryItem + StockMovement)
 - des lots de production (ProductionBatch)
 - des prévisions (SalesForecast & ForecastDetail)
 - des créneaux de livraison (DeliverySlot)
============================================================
"""

from __future__ import annotations
import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.db import Base


class Store(Base):
    """
    Table : stores
    ------------------------
    Représente un point de vente (supermarché, corner ou laboratoire),
    relié aux ventes, commandes, achats, stocks, production et prévisions.
    """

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
    # 🧱 Colonnes principales
    # ============================================================

    id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        primary_key=True,
        autoincrement=True,
        comment="Identifiant unique du point de vente",
    )

    code: Mapped[str] = mapped_column(
        sa.String(50),
        nullable=False,
        unique=True,
        index=True,
        comment="Code unique du magasin (ex: STR001)",
    )

    name: Mapped[str] = mapped_column(
        sa.String(100),
        nullable=False,
        unique=True,
        index=True,
        comment="Nom du point de vente (ex: Carrefour Bergerac)",
    )

    store_type: Mapped[str] = mapped_column(
        sa.Enum("LABO", "STORE", "CORNER", name="store_type_enum"),
        nullable=False,
        server_default=text("'STORE'"),
        comment="LABO = production / STORE = magasin / CORNER = point réduit",
    )

    city: Mapped[str | None] = mapped_column(
        sa.String(100),
        nullable=True,
        comment="Ville ou zone géographique",
    )

    address: Mapped[str | None] = mapped_column(
        sa.String(255),
        nullable=True,
        comment="Adresse complète du point de vente",
    )

    postal_code: Mapped[str | None] = mapped_column(
        sa.String(10),
        nullable=True,
        comment="Code postal du point de vente",
    )

    is_active: Mapped[bool] = mapped_column(
        sa.Boolean,
        nullable=False,
        server_default=text("1"),
        comment="Indique si le point de vente est actif",
    )

    # ============================================================
    # 🕓 Métadonnées (MySQL : pas de timezone)
    # ============================================================

    created_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime(timezone=False),
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Date de création du point de vente",
    )

    updated_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime(timezone=False),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
        comment="Dernière mise à jour du point de vente",
    )

    # ============================================================
    # 🔗 Relations ORM
    # ============================================================

    orders: Mapped[list["Order"]] = relationship(
        "Order",
        back_populates="store",
        cascade="save-update, merge",
        passive_deletes=True,
        lazy="selectin",
        doc="Commandes internes passées dans ce point de vente.",
    )

    sales: Mapped[list["Sale"]] = relationship(
        "Sale",
        back_populates="store",
        cascade="save-update, merge",
        passive_deletes=True,
        lazy="selectin",
        doc="Ventes effectuées dans ce point de vente.",
    )

    inventory_items: Mapped[list["InventoryItem"]] = relationship(
        "InventoryItem",
        back_populates="store",
        cascade="save-update, merge",
        passive_deletes=True,
        lazy="selectin",
        doc="Articles en stock dans ce point de vente.",
    )

    stock_movements_source: Mapped[list["StockMovement"]] = relationship(
        "StockMovement",
        foreign_keys="[StockMovement.source_store_id]",
        back_populates="source_store",
        cascade="save-update, merge",
        passive_deletes=True,
        lazy="selectin",
        doc="Mouvements sortants depuis ce magasin/labo.",
    )

    stock_movements_dest: Mapped[list["StockMovement"]] = relationship(
        "StockMovement",
        foreign_keys="[StockMovement.destination_store_id]",
        back_populates="destination_store",
        cascade="save-update, merge",
        passive_deletes=True,
        lazy="selectin",
        doc="Mouvements entrants vers ce magasin/labo.",
    )

    purchases: Mapped[list["Purchase"]] = relationship(
        "Purchase",
        back_populates="store",
        cascade="save-update, merge",
        passive_deletes=True,
        lazy="selectin",
        doc="Achats fournisseurs reçus dans ce point de vente.",
    )

    supplier_orders: Mapped[list["SupplierOrder"]] = relationship(
        "SupplierOrder",
        back_populates="store",
        cascade="save-update, merge",
        passive_deletes=True,
        lazy="selectin",
        doc="Commandes fournisseurs émises par ce point de vente.",
    )

    production_batches: Mapped[list["ProductionBatch"]] = relationship(
        "ProductionBatch",
        back_populates="store",
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Lots de production gérés ou produits par ce point de vente.",
    )

    sales_forecasts: Mapped[list["SalesForecast"]] = relationship(
        "SalesForecast",
        back_populates="store",
        cascade="save-update, merge",
        passive_deletes=True,
        lazy="selectin",
        doc="Prévisions agrégées associées à ce point de vente.",
    )

    forecast_details: Mapped[list["ForecastDetail"]] = relationship(
        "ForecastDetail",
        back_populates="store",
        cascade="save-update, merge",
        passive_deletes=True,
        lazy="selectin",
        doc="Détails des prévisions par jour et produit.",
    )

    customer_orders: Mapped[list["CustomerOrder"]] = relationship(
        "CustomerOrder",
        back_populates="store",
        cascade="save-update, merge",
        passive_deletes=True,
        lazy="selectin",
        doc="Commandes e-commerce clients associées à ce point de vente.",
    )

    delivery_slots: Mapped[list["DeliverySlot"]] = relationship(
        "DeliverySlot",
        back_populates="store",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="selectin",
        doc="Créneaux de livraison associés à ce magasin ou laboratoire.",
    )

    # ============================================================
    # 🧮 Méthodes utilitaires
    # ============================================================

    def as_dict(self) -> dict:
        """Retourne une représentation simplifiée du point de vente."""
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
