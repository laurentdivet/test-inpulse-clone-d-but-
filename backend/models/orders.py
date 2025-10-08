#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
Modèle : Order
------------------------------------------------------------
Représente une commande client (POS, e-commerce, API, etc.).

Chaque commande :
- est liée à un client (facultatif)
- est rattachée à un magasin (Store)
- contient plusieurs OrderItem (détails produits)
- peut générer des ventes (Sales)

Inclut des méthodes utilitaires pour calculer le total,
le nombre d’articles, etc.
============================================================
"""

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.db import Base


class Order(Base):
    __tablename__ = "orders"

    # ============================================================
    # 🧱 Colonnes principales
    # ============================================================
    id: Mapped[int] = mapped_column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        primary_key=True,
        autoincrement=True,
        comment="Identifiant unique de la commande client",
    )

    # --- Magasin associé ---
    store_id: Mapped[int | None] = mapped_column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        sa.ForeignKey("stores.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        index=True,
        comment="Magasin (Store) associé à la commande",
    )

    # --- Client associé (optionnel) ---
    customer_id: Mapped[int | None] = mapped_column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        sa.ForeignKey("customers.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        index=True,
        comment="Client ayant passé la commande",
    )

    total_amount: Mapped[float] = mapped_column(
        sa.Float,
        nullable=False,
        server_default="0.0",
        comment="Montant total de la commande (€ TTC)",
    )

    status: Mapped[str] = mapped_column(
        sa.Enum("pending", "completed", "cancelled", name="order_status"),
        nullable=False,
        server_default="pending",
        comment="Statut de la commande (en attente, terminée, annulée)",
    )

    source_system: Mapped[str | None] = mapped_column(
        sa.String(100),
        nullable=True,
        comment="Origine de la commande (POS, WooCommerce, Deliverect, API, etc.)",
    )

    order_date: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Date et heure de création de la commande",
    )

    created_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Horodatage de création en base",
    )

    updated_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        onupdate=func.current_timestamp(),
        comment="Dernière mise à jour en base",
    )

    # ============================================================
    # 🔗 Relations ORM
    # ============================================================
    store: Mapped["Store"] = relationship(
        "Store",
        back_populates="orders",
        lazy="joined",
        doc="Point de vente associé à cette commande.",
    )

    customer: Mapped["Customer"] = relationship(
        "Customer",
        back_populates="orders",
        lazy="joined",
        doc="Client lié à cette commande.",
    )

    order_items: Mapped[list["OrderItem"]] = relationship(
        "OrderItem",
        back_populates="order",
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Lignes d’articles vendus dans la commande.",
    )

    sales: Mapped[list["Sale"]] = relationship(
        "Sale",
        back_populates="order",
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Enregistrements de ventes générés à partir de cette commande.",
    )

    # ============================================================
    # ⚙️ Méthodes utilitaires
    # ============================================================
    def compute_total(self) -> float:
        """Recalcule le total de la commande à partir des OrderItems."""
        try:
            self.total_amount = round(
                sum(float(item.total_price or 0.0) for item in (self.order_items or [])), 2
            )
        except Exception:
            self.total_amount = 0.0
        return self.total_amount

    def item_count(self) -> int:
        """Retourne le nombre total d’articles (quantités cumulées)."""
        return int(sum(item.quantity or 0 for item in (self.order_items or [])))

    def average_item_price(self) -> float:
        """Retourne le prix moyen par article vendu."""
        total_qty = self.item_count()
        return round(self.total_amount / total_qty, 2) if total_qty > 0 else 0.0

    def mark_completed(self):
        """Marque la commande comme terminée."""
        self.status = "completed"

    def cancel(self, reason: str | None = None):
        """Annule la commande avec une raison optionnelle."""
        self.status = "cancelled"
        if reason:
            note = f"[ANNULATION] {reason}"
            self.source_system = f"{self.source_system or 'manual'} | {note}"

    def is_completed(self) -> bool:
        """Renvoie True si la commande est marquée comme terminée."""
        return self.status == "completed"

    def as_dict(self) -> dict:
        """Retourne une représentation simplifiée pour API / dashboard."""
        return {
            "id": self.id,
            "store_id": self.store_id,
            "store_name": getattr(self.store, "name", None),
            "customer_id": self.customer_id,
            "customer_name": getattr(self.customer, "name", None),
            "total_amount": self.total_amount,
            "status": self.status,
            "source_system": self.source_system,
            "order_date": self.order_date.isoformat() if self.order_date else None,
            "item_count": self.item_count(),
            "average_item_price": self.average_item_price(),
        }

    # ============================================================
    # 🧾 Représentation lisible
    # ============================================================
    def __repr__(self) -> str:
        return (
            f"<Order(id={self.id}, store_id={self.store_id}, customer_id={self.customer_id}, "
            f"total={self.total_amount}, status='{self.status}', "
            f"source='{self.source_system}', date={self.order_date})>"
        )
