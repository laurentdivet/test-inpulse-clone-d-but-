#!/usr/bin/env python3
"""
Modèle : User
----------------------------------------
Représente un utilisateur de l’application (admin, manager, user).
Gère les rôles, la sécurité, la traçabilité et l’activation des comptes.
"""

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func
from sqlalchemy.orm import Mapped, mapped_column
from backend.db import Base


class User(Base):
    """
    Table : users
    --------------------
    Contient les informations de connexion et de rôle :
    - email : identifiant unique
    - password_hash : mot de passe haché (bcrypt)
    - role : rôle applicatif ("admin", "manager", "user")
    - is_active : statut du compte
    - last_login : dernière connexion
    """

    __tablename__ = "users"

    # === Colonnes principales ===
    id: Mapped[int] = mapped_column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        primary_key=True,
        autoincrement=True,
        comment="Identifiant unique de l’utilisateur",
    )

    email: Mapped[str] = mapped_column(
        sa.String(255),
        unique=True,
        nullable=False,
        index=True,
        comment="Adresse e-mail unique servant d’identifiant de connexion",
    )

    password_hash: Mapped[str] = mapped_column(
        sa.String(255),
        nullable=False,
        comment="Mot de passe haché (bcrypt)",
    )

    role: Mapped[str] = mapped_column(
        sa.Enum("admin", "manager", "user", name="user_role"),
        nullable=False,
        server_default="user",
        index=True,
        comment="Rôle applicatif de l’utilisateur",
    )

    # === Statut et métadonnées ===
    is_active: Mapped[bool] = mapped_column(
        sa.Boolean().with_variant(mysql.TINYINT(1), "mysql"),
        nullable=False,
        server_default=sa.text("1"),
        comment="Compte actif (1) ou désactivé (0)",
    )

    last_login: Mapped[sa.DateTime | None] = mapped_column(
        sa.DateTime,
        nullable=True,
        comment="Horodatage de dernière connexion réussie",
    )

    created_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Date de création du compte utilisateur",
    )

    updated_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        onupdate=func.current_timestamp(),
        comment="Date de dernière mise à jour du profil",
    )

    # === Méthodes utilitaires ===
    def is_admin(self) -> bool:
        """Retourne True si l’utilisateur est administrateur."""
        return self.role == "admin"

    def is_manager(self) -> bool:
        """Retourne True si l’utilisateur est manager."""
        return self.role == "manager"

    def deactivate(self) -> None:
        """Désactive le compte utilisateur."""
        self.is_active = False

    def activate(self) -> None:
        """Réactive le compte utilisateur."""
        self.is_active = True

    def as_dict(self) -> dict:
        """Retourne une version simplifiée du profil (API / dashboard)."""
        return {
            "id": self.id,
            "email": self.email,
            "role": self.role,
            "is_active": self.is_active,
            "last_login": self.last_login.isoformat() if self.last_login else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

    # === Représentation ===
    def __repr__(self) -> str:
        return (
            f"<User(id={self.id}, email='{self.email}', role='{self.role}', "
            f"active={self.is_active}, created_at={self.created_at})>"
        )
