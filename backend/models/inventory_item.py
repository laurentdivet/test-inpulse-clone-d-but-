#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📦 Modèle : InventoryItem (Délice’Go v10.3 Stable ✅)
------------------------------------------------------------
Représente un article en stock (matière première, emballage,
produit semi-fini ou menu fini).

Chaque article appartient à un point de vente
(magasin ou laboratoire de production) et peut être relié à :
 - des fournisseurs (SupplierItem)
 - des achats (Purchase)
 - des mouvements de stock (StockMovement)
 - des alertes (AlertLog)
 - des journaux d’audit (InventoryAuditLog)
============================================================
"""

from __future__ import annotations
import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.db import Base


class InventoryItem(Base):
    """
    Table : inventory_items
    -----------------------
    Articles d’inventaire (matières premières, emballages,
    produits semi-finis ou finis).
    """

    __tablename__ = "inventory_items"
    __module__ = "backend.models.inventory_item"

    __table_args__ = (
        sa.UniqueConstraint("name", name="uq_inventoryitem_name"),
        sa.UniqueConstraint("ean", name="uq_inventoryitem_ean"),
        sa.Index("ix_inventoryitem_category", "category"),
        sa.Index("ix_inventoryitem_store_id", "store_id"),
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
        comment="Identifiant unique de l'article d'inventaire",
    )

    name: Mapped[str] = mapped_column(
        sa.String(255, collation="utf8mb4_unicode_ci"),
        nullable=False,
        unique=True,
        index=True,
        comment="Nom complet de l'article (ex : Riz Basmati, Boîte 1 L, etc.)",
    )

    ean: Mapped[str | None] = mapped_column(
        sa.String(13, collation="utf8mb4_unicode_ci"),
        nullable=True,
        unique=True,
        index=True,
        comment="Code-barres EAN13 si applicable",
    )

    category: Mapped[str | None] = mapped_column(
        sa.String(100, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Catégorie de l'article (aliment, emballage, boisson, etc.)",
    )

    reference_type: Mapped[str | None] = mapped_column(
        sa.String(50, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Type de référence (ingredient, menu_item, emballage, etc.)",
    )

    reference_name: Mapped[str | None] = mapped_column(
        sa.String(255, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Nom de la référence source (MenuItem / Ingredient / Produit fini)",
    )

    unit: Mapped[str] = mapped_column(
        sa.String(50, collation="utf8mb4_unicode_ci"),
        nullable=False,
        server_default=text("'unit'"),
        comment="Unité de mesure principale (ex : kg, L, pièce)",
    )

    unit_price: Mapped[float] = mapped_column(
        sa.Float,
        nullable=False,
        server_default=text("0.0"),
        comment="Prix unitaire moyen estimé (€ par unité)",
    )

    quantity: Mapped[float] = mapped_column(
        sa.Float,
        nullable=False,
        server_default=text("0.0"),
        comment="Quantité actuellement en stock",
    )

    reorder_threshold: Mapped[float | None] = mapped_column(
        sa.Float,
        nullable=True,
        comment="Seuil de réapprovisionnement (alerte si stock < seuil)",
    )

    store_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("stores.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=True,
        index=True,
        comment="Point de vente auquel appartient l’article",
    )

    created_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        comment="Date d’ajout de l’article",
    )

    updated_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
        comment="Dernière mise à jour de l’article",
    )

    # ============================================================
    # 🔗 Relations ORM
    # ============================================================

    store: Mapped["Store"] = relationship(
        "Store",
        back_populates="inventory_items",
        lazy="joined",
    )

    supplier_items: Mapped[list["SupplierItem"]] = relationship(
        "SupplierItem",
        back_populates="inventory_item",
        cascade="all, delete-orphan",
        lazy="selectin",
    )

    purchases: Mapped[list["Purchase"]] = relationship(
        "Purchase",
        back_populates="inventory_item",
        cascade="all, delete-orphan",
        lazy="selectin",
    )

    movements: Mapped[list["StockMovement"]] = relationship(
        "StockMovement",
        back_populates="item",
        cascade="all, delete-orphan",
        lazy="selectin",
    )

    alert_logs: Mapped[list["AlertLog"]] = relationship(
        "AlertLog",
        back_populates="inventory_item",
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Alertes ou anomalies associées à cet article (ex : stock négatif, rupture, etc.).",
    )

    audit_entries: Mapped[list["InventoryAuditLog"]] = relationship(
        "InventoryAuditLog",
        back_populates="inventory_item",
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Historique des ajustements de stock liés à cet article (InventoryAuditLog).",
    )

    # ============================================================
    # ⚙️ Méthodes utilitaires
    # ============================================================

    def compute_stock_value(self) -> float:
        """Retourne la valeur totale du stock (quantity × unit_price)."""
        try:
            return round(float(self.unit_price or 0.0) * float(self.quantity or 0.0), 2)
        except Exception:
            return 0.0

    def needs_reorder(self) -> bool:
        """Renvoie True si le stock est en dessous du seuil de réapprovisionnement."""
        try:
            if self.reorder_threshold is None:
                return False
            return float(self.quantity or 0.0) < float(self.reorder_threshold or 0.0)
        except Exception:
            return False

    # ============================================================
    # 🧮 Sérialisation
    # ============================================================

    def as_dict(self) -> dict:
        """Retourne une représentation simplifiée pour API / dashboard."""
        return {
            "id": self.id,
            "name": self.name,
            "ean": self.ean,
            "category": self.category,
            "reference_type": self.reference_type,
            "reference_name": self.reference_name,
            "unit": self.unit,
            "unit_price": float(self.unit_price or 0.0),
            "quantity": float(self.quantity or 0.0),
            "reorder_threshold": self.reorder_threshold,
            "store_id": self.store_id,
            "store_name": getattr(self.store, "name", None),
            "stock_value": self.compute_stock_value(),
            "needs_reorder": self.needs_reorder(),
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    # ============================================================
    # 🧾 Représentation lisible
    # ============================================================

    def __repr__(self) -> str:
        return (
            f"<InventoryItem(id={self.id}, name='{self.name}', "
            f"category='{self.category}', unit='{self.unit}', "
            f"price={self.unit_price}, qty={self.quantity}, "
            f"threshold={self.reorder_threshold}, store_id={self.store_id})>"
        )
