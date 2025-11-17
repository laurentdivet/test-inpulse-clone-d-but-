#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Modèle ORM : StockMovement – Délice’Go v14.x Stable
Journal complet des mouvements de stock :
 - IN / OUT
 - RESERVE / RELEASE
 - ADJUST
 - TRANSFER_IN / TRANSFER_OUT

Relie :
 - InventoryItem
 - Store (source/destination)
 - User (opérateur)
"""

from __future__ import annotations

from typing import TYPE_CHECKING
from datetime import datetime

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

# Base ORM unique
from backend.core.database import Base

if TYPE_CHECKING:
    from backend.models.inventory_item import InventoryItem
    from backend.models.user import User
    from backend.models.store import Store


class StockMovement(Base):
    __tablename__ = "stock_movements"
    __module__ = "backend.models.stock_movement"

    __table_args__ = (
        sa.Index("ix_stockmovement_item_id", "inventory_item_id"),
        sa.Index("ix_stockmovement_type", "movement_type"),
        sa.Index("ix_stockmovement_created_at", "created_at"),
        sa.Index("ix_stockmovement_source_store", "source_store_id"),
        sa.Index("ix_stockmovement_destination_store", "destination_store_id"),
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
        comment="ID unique du mouvement de stock",
    )

    inventory_item_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey(
            "inventory_items.id",
            name="fk_stockmovement_inventory_item",
            ondelete="CASCADE",
            onupdate="CASCADE",
        ),
        nullable=False,
        comment="Article concerné",
    )

    user_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey(
            "users.id",
            name="fk_stockmovement_user",
            ondelete="SET NULL",
            onupdate="CASCADE",
        ),
        nullable=True,
        comment="Utilisateur ayant déclenché le mouvement",
    )

    # ============================================================
    # Type de mouvement
    # ============================================================

    movement_type: Mapped[str] = mapped_column(
        sa.Enum(
            "IN",
            "OUT",
            "RESERVE",
            "RELEASE",
            "ADJUST",
            "TRANSFER_OUT",
            "TRANSFER_IN",
            name="movement_type_enum",
        ),
        nullable=False,
        comment="Type de mouvement",
    )

    quantity: Mapped[float] = mapped_column(
        sa.Float(),
        nullable=False,
        comment="Quantité brute du mouvement",
    )

    source: Mapped[str | None] = mapped_column(
        sa.String(100, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Origine du mouvement (pipeline, commande, inventaire, etc.)",
    )

    comment: Mapped[str | None] = mapped_column(
        sa.Text(collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Commentaire ou justification",
    )

    # ============================================================
    # Transfert inter-magasins
    # ============================================================

    source_store_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey(
            "stores.id",
            name="fk_stockmovement_source_store",
            ondelete="SET NULL",
            onupdate="CASCADE",
        ),
        nullable=True,
        comment="Magasin source (si transfert)",
    )

    destination_store_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey(
            "stores.id",
            name="fk_stockmovement_dest_store",
            ondelete="SET NULL",
            onupdate="CASCADE",
        ),
        nullable=True,
        comment="Magasin destination (si transfert)",
    )

    # ============================================================
    # Horodatage
    # ============================================================

    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Horodatage de création",
    )

    updated_at: Mapped[datetime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
        comment="Dernière mise à jour",
    )

    # ============================================================
    # Relations ORM
    # ============================================================

    item: Mapped["InventoryItem"] = relationship(
        "InventoryItem",
        back_populates="movements",
        lazy="selectin",
    )

    # 🔥 VERSION SÉCURISÉE : aucune relation inverse vers User côté User
    # (permet d'éviter l'erreur configure_mappers)
    user: Mapped["User | None"] = relationship(
        "User",
        lazy="selectin",
        foreign_keys="[StockMovement.user_id]",
    )

    source_store: Mapped["Store | None"] = relationship(
        "Store",
        foreign_keys="[StockMovement.source_store_id]",
        back_populates="stock_movements_source",
        lazy="selectin",
    )

    destination_store: Mapped["Store | None"] = relationship(
        "Store",
        foreign_keys="[StockMovement.destination_store_id]",
        back_populates="stock_movements_dest",
        lazy="selectin",
    )

    # ============================================================
    # Utilitaires
    # ============================================================

    def is_transfer(self) -> bool:
        return self.movement_type in {"TRANSFER_IN", "TRANSFER_OUT"}

    def is_adjustment(self) -> bool:
        return self.movement_type == "ADJUST"

    def signed_quantity(self) -> float:
        if self.movement_type in {"IN", "TRANSFER_IN", "RELEASE"}:
            return abs(self.quantity)
        if self.movement_type in {"OUT", "TRANSFER_OUT", "RESERVE"}:
            return -abs(self.quantity)
        return float(self.quantity)

    # ============================================================
    # Sérialisation
    # ============================================================

    def as_dict(self) -> dict:
        return {
            "id": self.id,
            "inventory_item_id": self.inventory_item_id,
            "item_name": getattr(self.item, "name", None),
            "movement_type": self.movement_type,
            "quantity": float(self.quantity),
            "signed_quantity": float(self.signed_quantity()),
            "source": self.source,
            "comment": self.comment,
            "source_store_id": self.source_store_id,
            "source_store_name": getattr(self.source_store, "name", None)
            if self.source_store else None,
            "destination_store_id": self.destination_store_id,
            "destination_store_name": getattr(self.destination_store, "name", None)
            if self.destination_store else None,
            "user_id": self.user_id,
            "user_email": getattr(self.user, "email", None) if self.user else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    # ============================================================
    # Représentation lisible
    # ============================================================

    def __repr__(self) -> str:
        return (
            f"<StockMovement(id={self.id}, item={self.inventory_item_id}, "
            f"type='{self.movement_type}', qty={self.quantity}, "
            f"src={self.source_store_id}, dest={self.destination_store_id})>"
        )
