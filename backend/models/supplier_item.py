#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🤝 Modèle : SupplierItem (Délice’Go v10.3 Stable ✅)
------------------------------------------------------------
Table d’association entre un fournisseur (Supplier) et un
article d’inventaire (InventoryItem), avec prix, quantités,
délais moyens et suivi des achats liés.

Chaque SupplierItem :
 - Relie un fournisseur à un article
 - Contient les infos de coût et logistique
 - Peut être référencé dans les achats (Purchase)

✅ Cohérence ORM ↔ MySQL
✅ Aligné avec Supplier, InventoryItem et Purchase
============================================================
"""

from __future__ import annotations
import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func, text
from backend.db import Base


class SupplierItem(Base):
    """
    Table : supplier_items
    ----------------------
    Association entre un fournisseur et un article d’inventaire,
    avec informations de prix, délais et quantités minimales.
    """

    __tablename__ = "supplier_items"
    __module__ = "backend.models.supplier_item"

    __table_args__ = (
        sa.UniqueConstraint(
            "supplier_id",
            "inventory_item_id",
            name="uq_supplieritem_supplier_inventory",
        ),
        sa.Index("ix_supplieritem_supplier_id", "supplier_id"),
        sa.Index("ix_supplieritem_inventory_item_id", "inventory_item_id"),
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
        comment="Identifiant unique du lien fournisseur ↔ article",
    )

    supplier_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("suppliers.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        index=True,
        comment="Fournisseur associé à cet article",
    )

    inventory_item_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("inventory_items.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        index=True,
        comment="Article d’inventaire proposé par le fournisseur",
    )

    unit_price: Mapped[float] = mapped_column(
        sa.Float,
        nullable=False,
        server_default=text("0.0"),
        comment="Prix unitaire fournisseur (€ HT ou TTC selon convention)",
    )

    min_order_qty: Mapped[float] = mapped_column(
        sa.Float,
        nullable=False,
        server_default=text("0.0"),
        comment="Quantité minimale de commande (ex: carton de 10 unités)",
    )

    delivery_delay_days: Mapped[int | None] = mapped_column(
        sa.Integer,
        nullable=True,
        comment="Délai moyen de livraison en jours ouvrés",
    )

    currency: Mapped[str] = mapped_column(
        sa.String(10),
        nullable=False,
        server_default=text("'EUR'"),
        comment="Devise utilisée pour le prix unitaire (par défaut EUR)",
    )

    is_active: Mapped[bool] = mapped_column(
        mysql.TINYINT(1),
        nullable=False,
        server_default=text("1"),
        comment="Indique si l’article est toujours actif chez le fournisseur",
    )

    created_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime(timezone=False),
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Date d’ajout du lien fournisseur-article",
    )

    updated_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime(timezone=False),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
        onupdate=text("CURRENT_TIMESTAMP"),
        comment="Dernière mise à jour du lien fournisseur-article",
    )

    # ============================================================
    # 🔗 Relations ORM
    # ============================================================

    supplier: Mapped["Supplier"] = relationship(
        "Supplier",
        back_populates="supplier_items",
        lazy="selectin",
        passive_deletes=True,
        doc="Fournisseur associé à cet article.",
    )

    inventory_item: Mapped["InventoryItem"] = relationship(
        "InventoryItem",
        back_populates="supplier_items",
        lazy="selectin",
        passive_deletes=True,
        doc="Article d’inventaire fourni par ce fournisseur.",
    )

    purchases: Mapped[list["Purchase"]] = relationship(
        "Purchase",
        back_populates="supplier_item",
        cascade="save-update, merge",
        passive_deletes=True,
        lazy="selectin",
        doc="Achats effectués auprès de ce fournisseur pour cet article.",
    )

    # ============================================================
    # ⚙️ Méthodes utilitaires
    # ============================================================

    def as_dict(self) -> dict:
        """Retourne une représentation sérialisée pour l’API/dashboard."""
        return {
            "id": self.id,
            "supplier_id": self.supplier_id,
            "supplier_name": getattr(self.supplier, "name", None),
            "inventory_item_id": self.inventory_item_id,
            "inventory_item_name": getattr(self.inventory_item, "name", None),
            "unit_price": float(self.unit_price or 0.0),
            "min_order_qty": float(self.min_order_qty or 0.0),
            "delivery_delay_days": self.delivery_delay_days,
            "currency": self.currency,
            "is_active": bool(self.is_active),
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    # ============================================================
    # 🧾 Représentation lisible
    # ============================================================

    def __repr__(self) -> str:
        return (
            f"<SupplierItem(id={self.id}, supplier_id={self.supplier_id}, "
            f"inventory_item_id={self.inventory_item_id}, price={self.unit_price}, "
            f"currency='{self.currency}', active={self.is_active})>"
        )
