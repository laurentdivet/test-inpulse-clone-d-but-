#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🏪 Modèle : Store (harmonisé DB + cohérence ORM totale ✅)
------------------------------------------------------------
Représente un point de vente physique (vitrine, corner
ou laboratoire de production).  
Chaque store est lié à :
- des ventes (Sale)
- des commandes (Order)
- des achats fournisseurs (Purchase)
- des commandes fournisseurs (SupplierOrder)
- des stocks (InventoryItem)
- des prévisions (SalesForecast & ForecastDetail)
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
    Représente un point de vente (supermarché, corner, etc.),
    relié aux ventes, commandes, achats, stocks et prévisions.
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
        sa.String(50, collation="utf8mb4_unicode_ci"),
        nullable=False,
        unique=True,
        index=True,
        comment="Code unique du magasin (ex: STR001)",
    )

    name: Mapped[str] = mapped_column(
        sa.String(100, collation="utf8mb4_unicode_ci"),
        nullable=False,
        unique=True,
        index=True,
        comment="Nom du point de vente (ex: Carrefour Bergerac)",
    )

    city: Mapped[str | None] = mapped_column(
        sa.String(100, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Ville ou zone géographique",
    )

    address: Mapped[str | None] = mapped_column(
        sa.String(255, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Adresse complète du point de vente",
    )

    postal_code: Mapped[str | None] = mapped_column(
        sa.String(10, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Code postal du point de vente",
    )

    # ============================================================
    # 🕓 Métadonnées
    # ============================================================
    created_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Date de création du point de vente",
    )

    updated_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
        comment="Dernière mise à jour du point de vente",
    )

    # ============================================================
    # 🔗 Relations ORM
    # ============================================================

    # --- Commandes clients ---
    orders: Mapped[list["Order"]] = relationship(
        "Order",
        back_populates="store",
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Commandes passées dans ce point de vente.",
    )

    # --- Ventes ---
    sales: Mapped[list["Sale"]] = relationship(
        "Sale",
        back_populates="store",
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Ventes effectuées dans ce point de vente.",
    )

    # --- Stocks ---
    inventory_items: Mapped[list["InventoryItem"]] = relationship(
        "InventoryItem",
        back_populates="store",
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Articles en stock dans ce point de vente.",
    )

    # --- Achats fournisseurs ---
    purchases: Mapped[list["Purchase"]] = relationship(
        "Purchase",
        back_populates="store",
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Achats reçus dans ce point de vente.",
    )

    # --- Commandes fournisseurs ---
    supplier_orders: Mapped[list["SupplierOrder"]] = relationship(
        "SupplierOrder",
        back_populates="store",
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Commandes fournisseurs émises par ce point de vente.",
    )

    # --- Prévisions agrégées (SalesForecast) ---
    sales_forecasts: Mapped[list["SalesForecast"]] = relationship(
        "SalesForecast",
        back_populates="store",
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Prévisions de ventes agrégées associées à ce point de vente.",
    )

    # --- Détails de prévisions (ForecastDetail) ---
    forecast_details: Mapped[list["ForecastDetail"]] = relationship(
        "ForecastDetail",
        back_populates="store",
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Prévisions journalières de ventes liées à ce point de vente.",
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
            "city": self.city,
            "address": self.address,
            "postal_code": self.postal_code,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    # ============================================================
    # 🧾 Représentation lisible
    # ============================================================
    def __repr__(self) -> str:
        return (
            f"<Store(id={self.id}, code='{self.code}', name='{self.name}', "
            f"city='{self.city}')>"
        )
