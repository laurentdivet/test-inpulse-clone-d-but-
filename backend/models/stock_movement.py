#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📦 Modèle : StockMovement (Délice’Go v10.3 Stable ✅)
------------------------------------------------------------
Historique des mouvements de stock Délice’Go :
 - Entrées / sorties
 - Réservations / libérations
 - Ajustements manuels
 - Transferts entre magasins et laboratoire

🔗 Liens :
 - InventoryItem → article concerné
 - Store → source / destination
 - User → opérateur ayant déclenché le mouvement
============================================================
"""

from __future__ import annotations
import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func, text
from backend.db import Base


class StockMovement(Base):
    """
    Table : stock_movements
    -----------------------
    Journal complet des mouvements de stock pour les articles d’inventaire.
    """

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
    # 🧱 Colonnes principales
    # ============================================================

    id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        primary_key=True,
        autoincrement=True,
        comment="Identifiant unique du mouvement de stock",
    )

    inventory_item_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("inventory_items.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        index=True,
        comment="Article concerné par le mouvement",
    )

    user_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("users.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        index=True,
        comment="Utilisateur à l’origine du mouvement (optionnel)",
    )

    movement_type: Mapped[str] = mapped_column(
        sa.Enum(
            "IN",             # Entrée de stock (réception, retour fournisseur)
            "OUT",            # Sortie de stock (vente, perte, casse)
            "RESERVE",        # Réservation (préparation commande)
            "RELEASE",        # Libération (annulation réservation)
            "ADJUST",         # Ajustement manuel d’inventaire
            "TRANSFER_OUT",   # Départ transfert inter-magasin
            "TRANSFER_IN",    # Arrivée transfert inter-magasin
            name="movement_type_enum",
        ),
        nullable=False,
        index=True,
        comment="Type de mouvement (entrée, sortie, ajustement, transfert...)",
    )

    quantity: Mapped[float] = mapped_column(
        sa.Float,
        nullable=False,
        comment="Quantité ajoutée (positive) ou retirée (négative) du stock",
    )

    source: Mapped[str | None] = mapped_column(
        sa.String(100, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Origine du mouvement (ex: pipeline, commande, inventaire manuel...)",
    )

    comment: Mapped[str | None] = mapped_column(
        sa.Text(collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Commentaire libre ou justification du mouvement",
    )

    # ============================================================
    # 🏬 Transferts inter-magasins
    # ============================================================

    source_store_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("stores.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        comment="Magasin/laboratoire source du transfert (si applicable)",
    )

    destination_store_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("stores.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        comment="Magasin/laboratoire de destination du transfert (si applicable)",
    )

    # ============================================================
    # 🕒 Horodatage
    # ============================================================

    created_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime(timezone=False),
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Horodatage du mouvement (UTC)",
    )

    updated_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime(timezone=False),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
        onupdate=text("CURRENT_TIMESTAMP"),
        comment="Dernière mise à jour de l’enregistrement",
    )

    # ============================================================
    # 🔗 Relations ORM
    # ============================================================

    item: Mapped["InventoryItem"] = relationship(
        "InventoryItem",
        back_populates="movements",
        lazy="selectin",
        passive_deletes=True,
        doc="Article d’inventaire concerné par le mouvement.",
    )

    user: Mapped["User | None"] = relationship(
        "User",
        back_populates="stock_movements",
        lazy="selectin",
        foreign_keys="[StockMovement.user_id]",
        passive_deletes=True,
        doc="Utilisateur ayant effectué le mouvement (si applicable).",
    )

    source_store: Mapped["Store | None"] = relationship(
        "Store",
        foreign_keys="[StockMovement.source_store_id]",
        back_populates="stock_movements_source",
        lazy="selectin",
        passive_deletes=True,
        doc="Magasin/labo source du transfert.",
    )

    destination_store: Mapped["Store | None"] = relationship(
        "Store",
        foreign_keys="[StockMovement.destination_store_id]",
        back_populates="stock_movements_dest",
        lazy="selectin",
        passive_deletes=True,
        doc="Magasin/labo de destination du transfert.",
    )

    # ============================================================
    # ⚙️ Méthodes utilitaires
    # ============================================================

    def is_transfer(self) -> bool:
        """Retourne True si le mouvement correspond à un transfert inter-magasin."""
        return self.movement_type in {"TRANSFER_IN", "TRANSFER_OUT"}

    def is_adjustment(self) -> bool:
        """Retourne True si le mouvement est un ajustement manuel."""
        return self.movement_type == "ADJUST"

    def signed_quantity(self) -> float:
        """
        Retourne la quantité avec le bon signe selon le type de mouvement :
        - IN / TRANSFER_IN / RELEASE → positif
        - OUT / TRANSFER_OUT / RESERVE → négatif
        - ADJUST → quantité telle quelle
        """
        if self.movement_type in {"IN", "TRANSFER_IN", "RELEASE"}:
            return abs(self.quantity)
        elif self.movement_type in {"OUT", "TRANSFER_OUT", "RESERVE"}:
            return -abs(self.quantity)
        return self.quantity

    def as_dict(self) -> dict:
        """Retourne une représentation JSON-ready du mouvement (API / dashboard)."""
        return {
            "id": self.id,
            "inventory_item_id": self.inventory_item_id,
            "item_name": getattr(self.item, "name", None),
            "movement_type": self.movement_type,
            "quantity": float(self.quantity or 0.0),
            "signed_quantity": float(self.signed_quantity()),
            "source": self.source,
            "comment": self.comment,
            "source_store_id": self.source_store_id,
            "source_store_name": getattr(self.source_store, "name", None),
            "destination_store_id": self.destination_store_id,
            "destination_store_name": getattr(self.destination_store, "name", None),
            "user_id": self.user_id,
            "user_name": getattr(self.user, "name", None),
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    # ============================================================
    # 🧾 Représentation lisible
    # ============================================================

    def __repr__(self) -> str:
        return (
            f"<StockMovement(id={self.id}, item_id={self.inventory_item_id}, "
            f"type='{self.movement_type}', qty={self.quantity}, "
            f"src_store={self.source_store_id}, dest_store={self.destination_store_id}, "
            f"user_id={self.user_id}, date={self.created_at})>"
        )
