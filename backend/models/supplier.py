#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Modèle : Supplier (Délice’Go v14.x Stable)
-----------------------------------------
Représente un fournisseur (matières premières, emballages, boissons…).

Relations :
 - SupplierItem (produits)
 - Ingredient
 - MenuItem
 - Purchase (achats)
 - SupplierOrder (commandes fournisseurs)
"""

from __future__ import annotations
from typing import TYPE_CHECKING
from datetime import datetime

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

# Base ORM unique du projet
from backend.core.database import Base

if TYPE_CHECKING:
    from backend.models.supplier_item import SupplierItem
    from backend.models.ingredient import Ingredient
    from backend.models.menu_item import MenuItem
    from backend.models.purchase import Purchase
    from backend.models.supplier_order import SupplierOrder


class Supplier(Base):
    """Fournisseur Délice’Go (matières premières, emballages, boissons…)."""

    __tablename__ = "suppliers"
    __module__ = "backend.models.supplier"

    __table_args__ = (
        sa.UniqueConstraint("name", name="uq_supplier_name"),
        sa.Index("ix_supplier_city", "city"),
        sa.Index("ix_supplier_country", "country"),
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
        comment="ID unique du fournisseur",
    )

    name: Mapped[str] = mapped_column(
        sa.String(255, collation="utf8mb4_unicode_ci"),
        nullable=False,
        unique=True,
        comment="Nom commercial du fournisseur",
    )

    contact_name: Mapped[str | None] = mapped_column(
        sa.String(255, collation="utf8mb4_unicode_ci"),
        nullable=True,
    )

    email: Mapped[str | None] = mapped_column(
        sa.String(255, collation="utf8mb4_unicode_ci"),
        nullable=True,
    )

    phone: Mapped[str | None] = mapped_column(
        sa.String(50, collation="utf8mb4_unicode_ci"),
        nullable=True,
    )

    # ============================================================
    # Localisation
    # ============================================================

    address: Mapped[str | None] = mapped_column(
        sa.String(255, collation="utf8mb4_unicode_ci"),
        nullable=True,
    )

    postal_code: Mapped[str | None] = mapped_column(
        sa.String(20, collation="utf8mb4_unicode_ci"),
        nullable=True,
    )

    city: Mapped[str | None] = mapped_column(
        sa.String(100, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Ville",
    )

    country: Mapped[str] = mapped_column(
        sa.String(100, collation="utf8mb4_unicode_ci"),
        nullable=False,
        server_default=text("'France'"),
    )

    # ============================================================
    # Légal & statut
    # ============================================================

    siret: Mapped[str | None] = mapped_column(
        sa.String(20, collation="utf8mb4_unicode_ci"),
        nullable=True,
    )

    is_active: Mapped[bool] = mapped_column(
        mysql.TINYINT(1),
        nullable=False,
        server_default=text("1"),
        comment="1 = actif, 0 = désactivé",
    )

    # ============================================================
    # Horodatage
    # ============================================================

    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
    )

    updated_at: Mapped[datetime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
    )

    # ============================================================
    # Relations ORM
    # ============================================================

    supplier_items: Mapped[list["SupplierItem"]] = relationship(
        "SupplierItem",
        back_populates="supplier",
        lazy="selectin",
        cascade="save-update, merge",
        doc="Articles proposés par ce fournisseur",
    )

    ingredients: Mapped[list["Ingredient"]] = relationship(
        "Ingredient",
        back_populates="supplier",
        lazy="selectin",
        cascade="save-update, merge",
    )

    menu_items: Mapped[list["MenuItem"]] = relationship(
        "MenuItem",
        back_populates="supplier",
        lazy="selectin",
        cascade="save-update, merge",
    )

    purchases: Mapped[list["Purchase"]] = relationship(
        "Purchase",
        back_populates="supplier",
        lazy="selectin",
        cascade="save-update, merge",
    )

    supplier_orders: Mapped[list["SupplierOrder"]] = relationship(
        "SupplierOrder",
        back_populates="supplier",
        lazy="selectin",
        cascade="save-update, merge",
    )

    # ============================================================
    # Utilitaires
    # ============================================================

    def as_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "contact_name": self.contact_name,
            "email": self.email,
            "phone": self.phone,
            "address": self.address,
            "postal_code": self.postal_code,
            "city": self.city,
            "country": self.country,
            "siret": self.siret,
            "is_active": bool(self.is_active),
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }

    def __repr__(self) -> str:
        return (
            f"<Supplier(id={self.id}, name='{self.name}', "
            f"city='{self.city}', active={bool(self.is_active)})>"
        )
