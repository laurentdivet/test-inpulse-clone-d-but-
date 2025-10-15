#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📦 Modèle : SupplierOrder (harmonisé DB + ORM stable)
------------------------------------------------------------
Représente une commande passée à un fournisseur.
Chaque commande peut être liée à un magasin et
regroupe plusieurs lignes d’achat (purchases).
Elle peut aussi être associée à des alertes (AlertLog)
générées pendant le pipeline.
============================================================
"""

from __future__ import annotations

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.db import Base


class SupplierOrder(Base):
    """
    Table : supplier_orders
    -----------------------
    Commandes passées à un fournisseur (par magasin éventuel).
    """

    __tablename__ = "supplier_orders"
    __module__ = "backend.models.supplier_order"
    __table_args__ = (
        sa.Index("ix_supplier_orders_supplier_id", "supplier_id"),
        sa.Index("ix_supplier_orders_store_id", "store_id"),
        sa.Index("ix_supplier_orders_order_date", "order_date"),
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
        comment="Identifiant unique de la commande fournisseur",
    )

    supplier_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("suppliers.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        comment="Fournisseur concerné par la commande",
    )

    store_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("stores.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        comment="Magasin émetteur (optionnel)",
    )

    status: Mapped[str] = mapped_column(
        sa.String(50, collation="utf8mb4_unicode_ci"),
        nullable=False,
        server_default=text("'pending'"),
        comment="Statut (pending, sent, received, cancelled...)",
    )

    total_amount: Mapped[float] = mapped_column(
        sa.Float,
        nullable=False,
        server_default=text("0.0"),
        comment="Montant total estimé de la commande",
    )

    order_date: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Date de création/émission de la commande fournisseur",
    )

    created_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Date de création de l'enregistrement",
    )

    updated_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
        comment="Date de dernière mise à jour",
    )

    # ============================================================
    # 🔗 Relations ORM
    # ============================================================

    supplier: Mapped["Supplier"] = relationship(
        "Supplier",
        back_populates="supplier_orders",
        lazy="joined",
        doc="Fournisseur lié à cette commande.",
    )

    store: Mapped["Store"] = relationship(
        "Store",
        back_populates="supplier_orders",
        lazy="joined",
        doc="Magasin émetteur de la commande (si applicable).",
    )

    purchases: Mapped[list["Purchase"]] = relationship(
        "Purchase",
        back_populates="supplier_order",
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Lignes d'achats associées à cette commande fournisseur.",
    )

    alerts: Mapped[list["AlertLog"]] = relationship(
        "AlertLog",
        back_populates="supplier_order",  # ✅ corrigé (avant : pipeline_run ❌)
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Alertes associées à cette commande fournisseur (monitoring pipeline, anomalies, etc.)",
    )

    # ============================================================
    # 🧾 Représentation lisible
    # ============================================================

    def __repr__(self) -> str:
        return (
            f"<SupplierOrder(id={self.id}, supplier_id={self.supplier_id}, "
            f"store_id={self.store_id}, status='{self.status}', total={self.total_amount})>"
        )
