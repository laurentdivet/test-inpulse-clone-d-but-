#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📦 Modèle : Sale (version stable harmonisée ✅)
------------------------------------------------------------
- Cohérent avec seed_database_v3.py et update_costs.py
- Colonne total_cost 💰 (coût total de revient)
- Colonne sales_date (avec “s”) pour compatibilité Dash/pipeline
- Index et contraintes alignés avec MySQL
============================================================
"""

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.db import Base


class Sale(Base):
    """
    Table : sales
    --------------------
    Enregistre une ligne de vente (item vendu).
    Liens :
      - Store (point de vente)
      - Order (commande d’origine, optionnelle)
      - MenuItem (produit vendu)
    """

    __tablename__ = "sales"
    __module__ = "backend.models.sale"
    __table_args__ = (
        # ⚠️ Attention : en MySQL, les NULL dans order_id empêchent l’unicité stricte.
        # Ici, on accepte plusieurs ventes sans order_id le même jour pour un même produit.
        sa.UniqueConstraint("order_id", "menu_item_id", "sales_date", name="uq_sale_unique_key"),
        sa.Index("ix_sales_store_id", "store_id"),
        sa.Index("ix_sales_menu_item_id", "menu_item_id"),
        sa.Index("ix_sales_order_id", "order_id"),
        sa.Index("ix_sales_sales_date", "sales_date"),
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
        comment="Identifiant unique de la vente",
    )

    store_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("stores.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        index=True,
        comment="Point de vente associé",
    )

    order_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("orders.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        index=True,
        comment="Commande associée (si applicable)",
    )

    menu_item_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("menu_items.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        index=True,
        comment="Produit vendu (MenuItem)",
    )

    quantity: Mapped[int] = mapped_column(
        sa.Integer,
        nullable=False,
        server_default=text("1"),
        comment="Quantité vendue",
    )

    unit_price: Mapped[float] = mapped_column(
        sa.Float,
        nullable=False,
        server_default=text("0.0"),
        comment="Prix unitaire de vente (€ TTC)",
    )

    total_price: Mapped[float] = mapped_column(
        sa.Float,
        nullable=False,
        server_default=text("0.0"),
        comment="Montant total de la vente (€ TTC)",
    )

    total_cost: Mapped[float] = mapped_column(
        sa.Float,
        nullable=True,
        server_default=text("0.0"),
        comment="Coût total de revient de la vente (€ HT estimé)",
    )

    sales_date: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime(timezone=True),
        nullable=False,
        index=True,
        server_default=func.now(),
        comment="Horodatage de la vente",
    )

    created_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        comment="Horodatage de création",
    )

    updated_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
        comment="Dernière mise à jour",
    )

    # ============================================================
    # 🔗 Relations ORM
    # ============================================================
    store: Mapped["Store"] = relationship(
        "Store",
        back_populates="sales",
        lazy="joined",
        doc="Point de vente de la transaction.",
    )

    order: Mapped["Order"] = relationship(
        "Order",
        back_populates="sales",
        lazy="joined",
        doc="Commande associée (si vente issue d’une commande).",
    )

    menu_item: Mapped["MenuItem"] = relationship(
        "MenuItem",
        back_populates="sales",
        lazy="joined",
        doc="Produit vendu.",
    )

    # ============================================================
    # ⚙️ Méthodes utilitaires
    # ============================================================
    def compute_total(self) -> float:
        """Calcule et met à jour total_price = unit_price × quantity."""
        try:
            self.total_price = round(float(self.unit_price or 0.0) * int(self.quantity or 0), 2)
        except Exception:
            self.total_price = 0.0
        return self.total_price

    def compute_cost(self, cost_price: float | None) -> float:
        """Calcule et met à jour total_cost = cost_price × quantity."""
        try:
            self.total_cost = round(float(cost_price or 0.0) * int(self.quantity or 0), 2)
        except Exception:
            self.total_cost = 0.0
        return self.total_cost

    def compute_from_menu_item(self) -> tuple[float, float]:
        """
        Calcule total_price et total_cost à partir du MenuItem lié :
          - total_price = unit_price × quantity (si unit_price absent → menu_item.selling_price)
          - total_cost  = cost_price × quantity (cost_price = recipe_cost() ou cost_price DB)
        Renvoie (total_price, total_cost).
        """
        # Prix unitaire : priorité à la col. unit_price, sinon prix du produit
        unit = float(self.unit_price if self.unit_price is not None else 0.0)
        if unit == 0.0 and self.menu_item is not None:
            unit = float(getattr(self.menu_item, "selling_price", 0.0))
        self.unit_price = round(unit, 2)

        # Coût unitaire via recette/cost_price
        cost_unit = 0.0
        if self.menu_item is not None:
            # compute_recipe_cost() prend en compte recipe ou cost_price du MenuItem
            try:
                cost_unit = float(self.menu_item.compute_recipe_cost())
            except Exception:
                cost_unit = float(getattr(self.menu_item, "cost_price", 0.0))

        return self.compute_total(), self.compute_cost(cost_unit)

    # ============================================================
    # 🧮 Sérialisation
    # ============================================================
    def as_dict(self) -> dict:
        """Représentation simplifiée pour API / dashboard."""
        return {
            "id": self.id,
            "store_id": self.store_id,
            "order_id": self.order_id,
            "menu_item_id": self.menu_item_id,
            "menu_item_name": getattr(self.menu_item, "name", None),
            "quantity": self.quantity,
            "unit_price": self.unit_price,
            "total_price": self.total_price,
            "total_cost": self.total_cost,
            "sales_date": self.sales_date.isoformat() if self.sales_date else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    # ============================================================
    # 🧾 Représentation lisible
    # ============================================================
    def __repr__(self) -> str:
        return (
            f"<Sale(id={self.id}, store_id={self.store_id}, order_id={self.order_id}, "
            f"menu_item_id={self.menu_item_id}, qty={self.quantity}, "
            f"unit={self.unit_price}, total={self.total_price}, cost={self.total_cost})>"
        )
