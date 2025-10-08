#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
Modèle : Store
------------------------------------------------------------
Représente un point de vente (vitrine, restaurant, corner)
pour le projet Inpulse-AI Clone / DéliceGo.

Chaque vente, commande et prévision est associée à un store
unique pour suivre les performances locales.

Exemples :
- DéliceGo Bergerac
- DéliceGo Bordeaux
- DéliceGo Périgueux
============================================================
"""

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func, text
from backend.db import Base


class Store(Base):
    __tablename__ = "stores"
    __table_args__ = (
        sa.UniqueConstraint("code", name="uq_store_code"),
        sa.UniqueConstraint("name", name="uq_store_name"),  # ✅ Nom unique
        sa.Index("ix_store_city", "city"),
        {"extend_existing": True},
    )

    # ============================================================
    # 🧱 Colonnes principales
    # ============================================================
    id: Mapped[int] = mapped_column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        primary_key=True,
        autoincrement=True,
        comment="Identifiant unique du point de vente",
    )

    name: Mapped[str] = mapped_column(
        sa.String(150),
        nullable=False,
        unique=True,
        index=True,
        comment="Nom du point de vente (ex: DéliceGo Bergerac)",
    )

    code: Mapped[str | None] = mapped_column(
        sa.String(20),
        nullable=True,
        unique=True,
        index=True,
        comment="Code interne unique du store (ex: DG-BEG, DG-BDX)",
    )

    city: Mapped[str | None] = mapped_column(
        sa.String(100),
        nullable=True,
        comment="Ville du point de vente",
    )

    address: Mapped[str | None] = mapped_column(
        sa.String(255),
        nullable=True,
        comment="Adresse complète du point de vente",
    )

    postal_code: Mapped[str | None] = mapped_column(
        sa.String(20),
        nullable=True,
        comment="Code postal du point de vente",
    )

    country: Mapped[str] = mapped_column(
        sa.String(100),
        nullable=False,
        server_default=text("'France'"),
        comment="Pays du point de vente (par défaut : France)",
    )

    latitude: Mapped[float | None] = mapped_column(
        sa.Float,
        nullable=True,
        comment="Latitude géographique (coordonnée GPS)",
    )

    longitude: Mapped[float | None] = mapped_column(
        sa.Float,
        nullable=True,
        comment="Longitude géographique (coordonnée GPS)",
    )

    is_active: Mapped[bool] = mapped_column(
        sa.Boolean().with_variant(mysql.TINYINT(1), "mysql"),
        nullable=False,
        server_default=text("1"),
        comment="Indique si le store est actif (1) ou inactif (0)",
    )

    created_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Date de création du point de vente dans la base",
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
    orders: Mapped[list["Order"]] = relationship(
        "Order",
        back_populates="store",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="selectin",
        doc="Commandes rattachées à ce point de vente.",
    )

    sales: Mapped[list["Sale"]] = relationship(
        "Sale",
        back_populates="store",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="selectin",
        doc="Lignes de ventes enregistrées pour ce store.",
    )

    forecasts: Mapped[list["SalesForecast"]] = relationship(
        "SalesForecast",
        back_populates="store",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="selectin",
        doc="Prévisions agrégées générées pour ce point de vente.",
    )

    forecast_details: Mapped[list["ForecastDetail"]] = relationship(
        "ForecastDetail",
        back_populates="store",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="selectin",
        doc="Prévisions détaillées (jour + produit) liées à ce point de vente.",
    )

    # ============================================================
    # 🧮 Méthodes utilitaires
    # ============================================================
    def full_address(self) -> str:
        """Retourne une adresse complète formatée."""
        parts = [self.address, self.postal_code, self.city, self.country]
        return ", ".join([p for p in parts if p])

    def as_dict(self) -> dict:
        """Retourne une version sérialisable (API / Dashboard)."""
        return {
            "id": self.id,
            "name": self.name,
            "code": self.code,
            "city": self.city,
            "address": self.address,
            "postal_code": self.postal_code,
            "country": self.country,
            "latitude": self.latitude,
            "longitude": self.longitude,
            "is_active": self.is_active,
            "full_address": self.full_address(),
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    def __repr__(self) -> str:
        return (
            f"<Store(id={self.id}, name='{self.name}', city='{self.city}', "
            f"active={self.is_active}, code='{self.code}')>"
        )
