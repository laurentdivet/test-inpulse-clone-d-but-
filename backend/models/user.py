"""
Modèle : User
Représente un utilisateur de l’application (admin, manager, user).
Contient les informations de connexion et de rôle.
"""

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func
from db import Base


class User(Base):
    __tablename__ = "users"

    # === Colonnes principales ===
    id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        primary_key=True,
        autoincrement=True,
    )

    email = sa.Column(sa.String(255), unique=True, nullable=False, index=True)
    password_hash = sa.Column(sa.String(255), nullable=False)
    role = sa.Column(sa.String(50), nullable=False, server_default="user")

    # === Métadonnées ===
    is_active = sa.Column(
        sa.Boolean().with_variant(mysql.TINYINT(1), "mysql"),
        nullable=False,
        server_default=sa.text("1"),
    )

    created_at = sa.Column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
    )
    updated_at = sa.Column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        onupdate=func.current_timestamp(),
    )

    # === Représentation ===
    def __repr__(self):
        return (
            f"<User(id={self.id}, email='{self.email}', "
            f"role='{self.role}', active={self.is_active})>"
        )
