#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🏭 Modèle : Supplier (harmonisé DB + ORM stable)
------------------------------------------------------------
Représente un fournisseur (ex : Maraîcher Paris, Boucherie Rungis...).
Chaque fournisseur peut fournir plusieurs ingrédients, produits,
commandes et achats. Sert de source principale pour les flux d’achat.
============================================================
"""

from __future__ import annotations

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.db import Base


class Supplier(Base):
    """
    Table : suppliers
    --------------------
    Représente un fournisseur partenaire.
    """

    __tablename__ = "suppliers"  # ✅ table au pluriel (MySQL)
    __module__ = "backend.models.supplier"  # ✅ module cohérent avec ton fichier supplier.py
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
    # 🧱 Colonnes principales
    # ============================================================

    id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        primary_key=True,
        autoincrement=True,
        comment="Identifiant unique du fournisseur",
    )

    name: Mapped[str] = mapped_column(
        sa.String(255, collation="utf8mb4_unicode_ci"),
        nullable=False,
        comment="Nom commercial du fournisseur (ex : Maraîcher Paris)",
    )

    contact_name: Mapped[str | None] = mapped_column(
        sa.String(255, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Nom du contact principal chez le fournisseur",
    )

    email: Mapped[str | None] = mapped_column(
        sa.String(255, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Adresse e-mail principale du fournisseur",
    )

    phone: Mapped[str | None] = mapped_column(
        sa.String(50, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Numéro de téléphone du fournisseur",
    )

    address: Mapped[str | None] = mapped_column(
        sa.String(255, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Adresse postale complète du fournisseur",
    )

    postal_code: Mapped[str | None] = mapped_column(
        sa.String(20, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Code postal du fournisseur",
    )

    city: Mapped[str | None] = mapped_column(
        sa.String(100, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Ville du fournisseur",
    )

    country: Mapped[str] = mapped_column(
        sa.String(100, collation="utf8mb4_unicode_ci"),
        nullable=False,
        server_default=text("'France'"),
        comment="Pays du fournisseur",
    )

    siret: Mapped[str | None] = mapped_column(
        sa.String(20, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Numéro SIRET (identifiant légal en France)",
    )

    is_active: Mapped[bool] = mapped_column(
        mysql.TINYINT(1),
        nullable=False,
        server_default=text("1"),
        comment="Indique si le fournisseur est actif (1) ou désactivé (0)",
    )

    created_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Date de création de l'enregistrement fournisseur",
    )

    updated_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
        comment="Date de dernière mise à jour du fournisseur",
    )

    # ============================================================
    # 🔗 Relations ORM
    # ============================================================

    supplier_items: Mapped[list["SupplierItem"]] = relationship(
        "SupplierItem",
        back_populates="supplier",
        cascade="all, delete-orphan",
        lazy="selectin",
    )

    ingredients: Mapped[list["Ingredient"]] = relationship(
        "Ingredient",
        back_populates="supplier",
        lazy="selectin",
    )

    menu_items: Mapped[list["MenuItem"]] = relationship(
        "MenuItem",
        back_populates="supplier",
        lazy="selectin",
    )

    purchases: Mapped[list["Purchase"]] = relationship(
        "Purchase",
        back_populates="supplier",
        cascade="all, delete-orphan",
        lazy="selectin",
    )

    supplier_orders: Mapped[list["SupplierOrder"]] = relationship(
        "SupplierOrder",
        back_populates="supplier",
        cascade="all, delete-orphan",
        lazy="selectin",
    )

    # ============================================================
    # ⚙️ Méthodes utilitaires
    # ============================================================

    def __repr__(self) -> str:
        return f"<Supplier(id={self.id}, name='{self.name}', city='{self.city}', active={self.is_active})>"
