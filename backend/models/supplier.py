#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🏭 Modèle : Supplier (Délice’Go v10.3 Stable ✅)
------------------------------------------------------------
Représente un fournisseur (ex : Maraîcher Paris, Boucherie Rungis...).

Chaque fournisseur peut fournir :
 - des ingrédients (Ingredient)
 - des produits finis (MenuItem)
 - des commandes (SupplierOrder)
 - des achats historiques (Purchase)
 - des lignes tarifaires (SupplierItem)

Utilisé dans :
 - le module Achats
 - la gestion des coûts matières
 - les dashboards fournisseurs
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
    -----------------
    Représente un fournisseur partenaire (alimentaire, emballage, etc.).
    """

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
    # 🧱 Colonnes principales
    # ============================================================

    id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        primary_key=True,
        autoincrement=True,
        comment="Identifiant unique du fournisseur",
    )

    name: Mapped[str] = mapped_column(
        sa.String(255),
        nullable=False,
        unique=True,
        comment="Nom commercial du fournisseur (ex : Maraîcher Paris)",
    )

    contact_name: Mapped[str | None] = mapped_column(
        sa.String(255),
        nullable=True,
        comment="Nom du contact principal chez le fournisseur",
    )

    email: Mapped[str | None] = mapped_column(
        sa.String(255),
        nullable=True,
        comment="Adresse e-mail principale du fournisseur",
    )

    phone: Mapped[str | None] = mapped_column(
        sa.String(50),
        nullable=True,
        comment="Numéro de téléphone du fournisseur",
    )

    address: Mapped[str | None] = mapped_column(
        sa.String(255),
        nullable=True,
        comment="Adresse postale complète du fournisseur",
    )

    postal_code: Mapped[str | None] = mapped_column(
        sa.String(20),
        nullable=True,
        comment="Code postal du fournisseur",
    )

    city: Mapped[str | None] = mapped_column(
        sa.String(100),
        nullable=True,
        index=True,
        comment="Ville du fournisseur",
    )

    country: Mapped[str] = mapped_column(
        sa.String(100),
        nullable=False,
        server_default=text("'France'"),
        comment="Pays du fournisseur (par défaut France)",
    )

    siret: Mapped[str | None] = mapped_column(
        sa.String(20),
        nullable=True,
        comment="Numéro SIRET du fournisseur (identifiant légal en France)",
    )

    is_active: Mapped[bool] = mapped_column(
        mysql.TINYINT(1),
        nullable=False,
        server_default=text("1"),
        comment="Indique si le fournisseur est actif (1) ou désactivé (0)",
    )

    created_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime(timezone=False),
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Date de création de l’enregistrement fournisseur",
    )

    updated_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime(timezone=False),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
        onupdate=text("CURRENT_TIMESTAMP"),
        comment="Date de dernière mise à jour du fournisseur",
    )

    # ============================================================
    # 🔗 Relations ORM
    # ============================================================

    supplier_items: Mapped[list["SupplierItem"]] = relationship(
        "SupplierItem",
        back_populates="supplier",
        cascade="save-update, merge",
        passive_deletes=True,
        lazy="selectin",
        doc="Articles proposés par le fournisseur (prix, conditionnement, etc.)",
    )

    ingredients: Mapped[list["Ingredient"]] = relationship(
        "Ingredient",
        back_populates="supplier",
        cascade="save-update, merge",
        passive_deletes=True,
        lazy="selectin",
        doc="Ingrédients fournis par ce fournisseur.",
    )

    menu_items: Mapped[list["MenuItem"]] = relationship(
        "MenuItem",
        back_populates="supplier",
        cascade="save-update, merge",
        passive_deletes=True,
        lazy="selectin",
        doc="Produits finis (menus, plats, boissons) liés à ce fournisseur.",
    )

    purchases: Mapped[list["Purchase"]] = relationship(
        "Purchase",
        back_populates="supplier",
        cascade="save-update, merge",
        passive_deletes=True,
        lazy="selectin",
        doc="Achats effectués auprès de ce fournisseur (historique).",
    )

    supplier_orders: Mapped[list["SupplierOrder"]] = relationship(
        "SupplierOrder",
        back_populates="supplier",
        cascade="save-update, merge",
        passive_deletes=True,
        lazy="selectin",
        doc="Commandes fournisseurs enregistrées dans le système.",
    )

    # ============================================================
    # ⚙️ Méthodes utilitaires
    # ============================================================

    def as_dict(self) -> dict:
        """Retourne une représentation JSON complète du fournisseur."""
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
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    # ============================================================
    # 🧾 Représentation lisible
    # ============================================================

    def __repr__(self) -> str:
        """Affichage lisible pour debug et logs."""
        return (
            f"<Supplier(id={self.id}, name='{self.name}', "
            f"city='{self.city}', active={self.is_active})>"
        )
