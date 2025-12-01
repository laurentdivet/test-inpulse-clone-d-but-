#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📦 Modèle : ReceptionDetail (Phase 2 - Délice'Go v14.x)
------------------------------------------------------------
Détails de réception marchandises avec écarts :
 - Quantité commandée vs reçue
 - Prix commandé vs facturé
 - Condition des produits (OK, DAMAGED, WRONG_PRODUCT)
 - Notes et observations
============================================================
"""

from __future__ import annotations
from typing import TYPE_CHECKING
from datetime import datetime
from decimal import Decimal

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.core.database import Base

if TYPE_CHECKING:
    from backend.models.supplier_order import SupplierOrder
    from backend.models.supplier_item import SupplierItem
    from backend.models.ingredient import Ingredient
    from backend.models.user import User


class ReceptionDetail(Base):
    """
    Table : reception_details
    Enregistre les détails de réception d'une commande fournisseur
    avec les écarts de quantité, prix et qualité.
    """

    __tablename__ = "reception_details"
    __module__ = "backend.models.reception_detail"

    __table_args__ = (
        sa.Index("ix_receptiondetail_supplier_order_id", "supplier_order_id"),
        sa.Index("ix_receptiondetail_received_at", "received_at"),
        sa.Index("ix_receptiondetail_condition", "condition"),
        {
            "mysql_engine": "InnoDB",
            "mysql_charset": "utf8mb4",
            "mysql_collate": "utf8mb4_unicode_ci",
        },
    )

    # ============================================================
    # Identité
    # ============================================================

    id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        primary_key=True,
        autoincrement=True,
        comment="Identifiant unique du détail de réception",
    )

    # ============================================================
    # Références
    # ============================================================

    supplier_order_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey(
            "supplier_orders.id",
            name="fk_receptiondetail_supplier_order",
            ondelete="CASCADE",
            onupdate="CASCADE",
        ),
        nullable=False,
        comment="ID de la commande fournisseur",
    )

    supplier_item_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey(
            "supplier_items.id",
            name="fk_receptiondetail_supplier_item",
            ondelete="SET NULL",
            onupdate="CASCADE",
        ),
        nullable=True,
        comment="ID de l'article fournisseur commandé",
    )

    ingredient_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey(
            "ingredients.id",
            name="fk_receptiondetail_ingredient",
            ondelete="SET NULL",
            onupdate="CASCADE",
        ),
        nullable=True,
        comment="ID de l'ingrédient/article lié",
    )

    # Alias pour compatibilité avec les tests (inventory_item_id = supplier_item_id)
    @property
    def inventory_item_id(self) -> int | None:
        return self.supplier_item_id
    
    @inventory_item_id.setter
    def inventory_item_id(self, value: int | None):
        self.supplier_item_id = value

    # ============================================================
    # Quantités
    # ============================================================

    quantity_ordered: Mapped[Decimal] = mapped_column(
        sa.Numeric(12, 3),
        nullable=False,
        server_default=text("0.000"),
        comment="Quantité commandée",
    )

    quantity_received: Mapped[Decimal] = mapped_column(
        sa.Numeric(12, 3),
        nullable=False,
        server_default=text("0.000"),
        comment="Quantité effectivement reçue",
    )

    quantity_variance: Mapped[Decimal] = mapped_column(
        sa.Numeric(12, 3),
        nullable=False,
        server_default=text("0.000"),
        comment="Écart de quantité (reçu - commandé)",
    )

    # ============================================================
    # Prix
    # ============================================================

    unit_price_ordered: Mapped[Decimal] = mapped_column(
        sa.Numeric(10, 3),
        nullable=False,
        server_default=text("0.000"),
        comment="Prix unitaire commandé",
    )

    unit_price_invoiced: Mapped[Decimal | None] = mapped_column(
        sa.Numeric(10, 3),
        nullable=True,
        comment="Prix unitaire facturé (si différent)",
    )

    price_variance: Mapped[Decimal] = mapped_column(
        sa.Numeric(10, 3),
        nullable=False,
        server_default=text("0.000"),
        comment="Écart de prix unitaire",
    )

    # ============================================================
    # Condition & Qualité
    # ============================================================

    condition: Mapped[str] = mapped_column(
        sa.Enum(
            "OK",              # Conforme
            "DAMAGED",         # Endommagé
            "WRONG_PRODUCT",   # Mauvais produit
            "EXPIRED",         # Date périmée
            "MISSING",         # Manquant
            name="reception_condition_enum",
        ),
        nullable=False,
        server_default=text("'OK'"),
        comment="État de la marchandise reçue",
    )

    notes: Mapped[str | None] = mapped_column(
        sa.Text(collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Notes libres sur la réception",
    )

    # ============================================================
    # Métadonnées
    # ============================================================

    received_at: Mapped[datetime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Date/heure de réception",
    )

    received_by_user_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey(
            "users.id",
            name="fk_receptiondetail_received_by",
            ondelete="SET NULL",
            onupdate="CASCADE",
        ),
        nullable=True,
        comment="Utilisateur ayant réceptionné",
    )

    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Date de création",
    )

    # ============================================================
    # Relations ORM
    # ============================================================

    supplier_order: Mapped["SupplierOrder"] = relationship(
        "SupplierOrder",
        back_populates="reception_details",
        lazy="selectin",
        doc="Commande fournisseur associée.",
    )

    supplier_item: Mapped["SupplierItem | None"] = relationship(
        "SupplierItem",
        lazy="selectin",
        doc="Article fournisseur commandé.",
    )

    ingredient: Mapped["Ingredient | None"] = relationship(
        "Ingredient",
        lazy="selectin",
        doc="Ingrédient/article lié.",
    )

    received_by_user: Mapped["User | None"] = relationship(
        "User",
        lazy="selectin",
        doc="Utilisateur ayant réceptionné.",
    )

    # ============================================================
    # Méthodes utilitaires
    # ============================================================

    def calculate_variances(self) -> None:
        """Calcule automatiquement les écarts de quantité et prix."""
        self.quantity_variance = self.quantity_received - self.quantity_ordered
        
        if self.unit_price_invoiced is not None:
            self.price_variance = self.unit_price_invoiced - self.unit_price_ordered
        else:
            self.price_variance = Decimal("0.000")

    def has_quantity_variance(self, tolerance: float = 0.01) -> bool:
        """Vérifie s'il y a un écart de quantité significatif."""
        return abs(float(self.quantity_variance)) > tolerance

    def has_price_variance(self, tolerance: float = 0.01) -> bool:
        """Vérifie s'il y a un écart de prix significatif."""
        return abs(float(self.price_variance)) > tolerance

    def is_problematic(self) -> bool:
        """Retourne True si la réception pose problème."""
        return (
            self.condition != "OK" or
            self.has_quantity_variance(tolerance=0.5) or
            self.has_price_variance(tolerance=0.1)
        )

    # ============================================================
    # Sérialisation
    # ============================================================

    def as_dict(self) -> dict:
        return {
            "id": self.id,
            "supplier_order_id": self.supplier_order_id,
            "supplier_item_id": self.supplier_item_id,
            "ingredient_id": self.ingredient_id,
            "ingredient_name": getattr(self.ingredient, "name", None) if self.ingredient else None,
            "quantity_ordered": float(self.quantity_ordered),
            "quantity_received": float(self.quantity_received),
            "quantity_variance": float(self.quantity_variance),
            "unit_price_ordered": float(self.unit_price_ordered),
            "unit_price_invoiced": float(self.unit_price_invoiced) if self.unit_price_invoiced else None,
            "price_variance": float(self.price_variance),
            "condition": self.condition,
            "notes": self.notes,
            "received_at": self.received_at.isoformat() if self.received_at else None,
            "received_by_user_id": self.received_by_user_id,
            "is_problematic": self.is_problematic(),
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

    # ============================================================
    # Représentation
    # ============================================================

    def __repr__(self) -> str:
        return (
            f"<ReceptionDetail(id={self.id}, order_id={self.supplier_order_id}, "
            f"qty_ordered={self.quantity_ordered}, qty_received={self.quantity_received}, "
            f"condition='{self.condition}')>"
        )
