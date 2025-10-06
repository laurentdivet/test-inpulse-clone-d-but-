"""
Modèle : Supplier
----------------------------------------
Représente un fournisseur (ex : Maraîcher Paris, Boucherie Rungis...).
Chaque fournisseur peut fournir plusieurs ingrédients, produits,
commandes et achats. Sert de source principale pour les flux d’achat.
"""

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from db import Base


class Supplier(Base):
    __tablename__ = "suppliers"

    # === Colonnes principales ===
    id: Mapped[int] = mapped_column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        primary_key=True,
        autoincrement=True,
        comment="Identifiant unique du fournisseur",
    )

    name: Mapped[str] = mapped_column(
        sa.String(255),
        nullable=False,
        unique=True,
        index=True,
        comment="Nom commercial du fournisseur (ex: Maraîcher Paris)",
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
        comment="Adresse postale du fournisseur",
    )

    city: Mapped[str | None] = mapped_column(
        sa.String(100),
        nullable=True,
        comment="Ville du fournisseur",
    )

    country: Mapped[str] = mapped_column(
        sa.String(100),
        nullable=False,
        server_default="France",
        comment="Pays du fournisseur",
    )

    is_active: Mapped[bool] = mapped_column(
        sa.Boolean().with_variant(mysql.TINYINT(1), "mysql"),
        nullable=False,
        server_default=sa.text("1"),
        comment="Indique si le fournisseur est actif (1) ou désactivé (0)",
    )

    created_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        server_default=func.current_timestamp(),
        nullable=False,
        comment="Date de création de l'enregistrement fournisseur",
    )

    updated_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        server_default=func.current_timestamp(),
        onupdate=func.current_timestamp(),
        nullable=False,
        comment="Date de dernière mise à jour du fournisseur",
    )

    # === Relations ORM ===
    ingredients: Mapped[list["Ingredient"]] = relationship(
        "Ingredient",
        back_populates="supplier",
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Ingrédients fournis par ce fournisseur",
    )

    purchases: Mapped[list["Purchase"]] = relationship(
        "Purchase",
        back_populates="supplier",
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Achats effectués auprès de ce fournisseur",
    )

    supplier_orders: Mapped[list["SupplierOrder"]] = relationship(
        "SupplierOrder",
        back_populates="supplier",
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Commandes fournisseurs associées",
    )

    supplier_items: Mapped[list["SupplierItem"]] = relationship(
        "SupplierItem",
        back_populates="supplier",
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Articles proposés par ce fournisseur",
    )

    menu_items: Mapped[list["MenuItem"]] = relationship(
        "MenuItem",
        back_populates="supplier",
        lazy="selectin",
        doc="Produits vendables associés à ce fournisseur",
    )

    # === Méthodes utilitaires ===
    def full_address(self) -> str:
        """Retourne une adresse complète sous forme lisible."""
        parts = [self.address, self.city, self.country]
        return ", ".join([p for p in parts if p])

    def activate(self) -> None:
        """Active le fournisseur (is_active=True)."""
        self.is_active = True

    def deactivate(self) -> None:
        """Désactive le fournisseur (is_active=False)."""
        self.is_active = False

    def as_dict(self) -> dict:
        """Retourne une représentation simplifiée pour API / Dashboard."""
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "phone": self.phone,
            "address": self.address,
            "city": self.city,
            "country": self.country,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    # === Représentation ===
    def __repr__(self) -> str:
        return (
            f"<Supplier(id={self.id}, name='{self.name}', "
            f"email='{self.email}', phone='{self.phone}', "
            f"city='{self.city}', active={self.is_active})>"
        )
