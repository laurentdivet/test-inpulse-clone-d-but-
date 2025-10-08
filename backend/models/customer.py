"""
Modèle : Customer
----------------------------------------
Représente un client (particulier ou professionnel).
Permet d’historiser ses commandes et d’en extraire des statistiques
(chiffre d’affaires, date de dernière commande, etc.).
"""

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.db import Base


class Customer(Base):
    __tablename__ = "customers"

    # === Colonnes principales ===
    id: Mapped[int] = mapped_column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        primary_key=True,
        autoincrement=True,
        comment="Identifiant unique du client",
    )

    name: Mapped[str] = mapped_column(
        sa.String(255),
        nullable=False,
        index=True,
        comment="Nom complet du client (particulier ou entreprise)",
    )

    email: Mapped[str | None] = mapped_column(
        sa.String(255),
        unique=True,
        nullable=True,
        index=True,
        comment="Adresse email unique du client",
    )

    phone: Mapped[str | None] = mapped_column(
        sa.String(50),
        nullable=True,
        comment="Numéro de téléphone du client",
    )

    city: Mapped[str | None] = mapped_column(
        sa.String(100),
        nullable=True,
        comment="Ville du client",
    )

    country: Mapped[str] = mapped_column(
        sa.String(100),
        nullable=False,
        server_default=text("'France'"),
        comment="Pays du client",
    )

    is_active: Mapped[bool] = mapped_column(
        sa.Boolean().with_variant(mysql.TINYINT(1), "mysql"),
        nullable=False,
        server_default=text("1"),
        comment="Client actif (1) ou inactif (0)",
    )

    created_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        server_default=func.current_timestamp(),
        nullable=False,
        comment="Date de création du client dans le système",
    )

    updated_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
        nullable=False,
        comment="Date de dernière mise à jour du profil client",
    )

    # === Relations ===
    orders: Mapped[list["Order"]] = relationship(
        "Order",
        back_populates="customer",
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Commandes passées par ce client",
    )

    # === Méthodes utilitaires ===
    def total_spent(self) -> float:
        """Retourne le total dépensé par le client sur toutes ses commandes."""
        if not self.orders:
            return 0.0
        return round(sum(order.total_amount or 0.0 for order in self.orders), 2)

    def last_order_date(self):
        """Retourne la date de la dernière commande passée (ou None)."""
        if not self.orders:
            return None
        return max(
            (order.created_at for order in self.orders if order.created_at),
            default=None,
        )

    def as_dict(self) -> dict:
        """Retourne un dictionnaire simplifié (API / dashboard)."""
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "phone": self.phone,
            "city": self.city,
            "country": self.country,
            "is_active": self.is_active,
            "total_spent": self.total_spent(),
            "last_order_date": (
                self.last_order_date().isoformat() if self.last_order_date() else None
            ),
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }

    # === Représentation lisible ===
    def __repr__(self) -> str:
        return (
            f"<Customer(id={self.id}, name='{self.name}', "
            f"email='{self.email}', city='{self.city}', active={self.is_active})>"
        )
