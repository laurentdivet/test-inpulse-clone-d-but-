#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
Modèle : InventoryItem (harmonisé DB)
------------------------------------------------------------
Représente un article en stock (matière première, emballage,
ou produit semi-fini). Chaque article appartient à un store
et peut être lié à plusieurs fournisseurs (SupplierItem)
et à plusieurs achats (Purchase).
============================================================
"""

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
    produits semi-finis...).
    """

    __tablename__ = "inventory_items"
    __table_args__ = (
        sa.UniqueConstraint("name", name="uq_inventoryitem_name"),
        sa.UniqueConstraint("ean", name="uq_inventoryitem_ean"),
        sa.Index("ix_inventoryitem_category", "category"),
        {"mysql_engine": "InnoDB", "mysql_collate": "utf8mb4_unicode_ci"},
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
        comment="Nom complet de l'article (ex: Riz Basmati, Boîte 1L, Couvercle carton...)",
    )

    ean: Mapped[str | None] = mapped_column(
        sa.String(13, collation="utf8mb4_unicode_ci"),
        nullable=True,
        unique=True,
        index=True,
        comment="Code-barres EAN-13 si applicable",
    )

    category: Mapped[str | None] = mapped_column(
        sa.String(100, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Catégorie de l'article (aliment, emballage, boisson, etc.)",
    )

    unit: Mapped[str] = mapped_column(
        sa.String(50, collation="utf8mb4_unicode_ci"),
        nullable=False,
        server_default=text("'unit'"),
        comment="Unité de mesure principale (ex: kg, L, pièce)",
    )

    unit_price: Mapped[float] = mapped_column(
        sa.Float,
        nullable=False,
        server_default=text("0.0"),
        comment="Prix unitaire moyen estimé (€ par unité)",
    )

    stock_quantity: Mapped[float] = mapped_column(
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

    # 🔑 Ajout du lien vers Store (clé étrangère indispensable)
    store_id: Mapped[int | None] = mapped_column(
        sa.ForeignKey("stores.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
        comment="Identifiant du point de vente auquel appartient cet article",
    )

    created_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Date d’ajout de l’article dans le système",
    )

    updated_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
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
        lazy="selectin",
        doc="Point de vente auquel cet article appartient.",
    )

    supplier_items: Mapped[list["SupplierItem"]] = relationship(
        "SupplierItem",
        back_populates="inventory_item",
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Relations entre cet article et les fournisseurs qui le proposent.",
    )

    purchases: Mapped[list["Purchase"]] = relationship(
        "Purchase",
        back_populates="inventory_item",
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Achats liés à cet article dans la base d’historique.",
    )

    # ============================================================
    # ⚙️ Méthodes utilitaires
    # ============================================================
    def compute_stock_value(self) -> float:
        """Retourne la valeur totale du stock (stock_quantity × unit_price)."""
        try:
            return round(float(self.unit_price or 0) * float(self.stock_quantity or 0), 2)
        except Exception:
            return 0.0

    def needs_reorder(self) -> bool:
        """Renvoie True si le stock est en dessous du seuil de réapprovisionnement."""
        try:
            if self.reorder_threshold is None:
                return False
            return float(self.stock_quantity or 0) < float(self.reorder_threshold or 0)
        except Exception:
            return False

    # ============================================================
    # 🧮 Sérialisation
    # ============================================================
    def as_dict(self) -> dict:
        """Retourne une représentation simplifiée pour API / dashboard."""
        return {
            "id": self.id,
            "store_id": self.store_id,
            "name": self.name,
            "ean": self.ean,
            "category": self.category,
            "unit": self.unit,
            "unit_price": self.unit_price,
            "stock_quantity": self.stock_quantity,
            "reorder_threshold": self.reorder_threshold,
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
            f"<InventoryItem(id={self.id}, name='{self.name}', category='{self.category}', "
            f"unit='{self.unit}', price={self.unit_price}, stock={self.stock_quantity}, "
            f"threshold={self.reorder_threshold}, store_id={self.store_id})>"
        )
