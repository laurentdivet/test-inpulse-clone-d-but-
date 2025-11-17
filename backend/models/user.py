#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
👤 Modèle : User (Délice’Go v14.x Stable)
============================================================
"""

from __future__ import annotations

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

# ✅ IMPORT CORRIGÉ & FINAL : Base unique DU PROJET
from backend.core.database import Base


class User(Base):
    """
    Table : users
    --------------------
    Comptes utilisateurs + rôles :
      - email unique
      - mot de passe hashé
      - rôle : admin / manager / user
      - états : actif, superuser
    """

    __tablename__ = "users"
    __module__ = "backend.models.user"

    __table_args__ = (
        sa.UniqueConstraint("email", name="uq_user_email"),
        sa.Index("ix_user_role", "role"),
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
        comment="Identifiant unique",
    )

    email: Mapped[str] = mapped_column(
        sa.String(255),
        nullable=False,
        unique=True,
        index=True,
        comment="Adresse e-mail unique",
    )

    full_name: Mapped[str | None] = mapped_column(
        sa.String(255),
        nullable=True,
        comment="Nom complet",
    )

    city: Mapped[str | None] = mapped_column(
        sa.String(100),
        nullable=True,
        comment="Ville de résidence",
    )

    phone: Mapped[str | None] = mapped_column(
        sa.String(50),
        nullable=True,
        comment="Numéro de téléphone",
    )

    password_hash: Mapped[str] = mapped_column(
        sa.String(255),
        nullable=False,
        comment="Mot de passe haché (bcrypt)",
    )

    role: Mapped[str] = mapped_column(
        sa.Enum("admin", "manager", "user", name="user_role_enum"),
        nullable=False,
        server_default=text("'user'"),
        comment="Rôle applicatif",
    )

    # ============================================================
    # ⚙️ Statut & métadonnées
    # ============================================================

    is_active: Mapped[bool] = mapped_column(
        mysql.TINYINT(1),
        nullable=False,
        server_default=text("1"),
        comment="Compte actif",
    )

    is_superuser: Mapped[bool] = mapped_column(
        mysql.TINYINT(1),
        nullable=False,
        server_default=text("0"),
        comment="Utilisateur super-admin",
    )

    last_login: Mapped[sa.DateTime | None] = mapped_column(
        sa.DateTime(timezone=False),
        nullable=True,
        comment="Dernière connexion",
    )

    created_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime(timezone=False),
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Date de création",
    )

    updated_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime(timezone=False),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
        onupdate=text("CURRENT_TIMESTAMP"),
        comment="Dernière modification",
    )

    # ============================================================
    # 🔗 Relations ORM
    # ============================================================

    stock_movements: Mapped[list["StockMovement"]] = relationship(
        "StockMovement",
        back_populates="user",
        lazy="selectin",
        cascade="save-update, merge",
        passive_deletes=True,
    )

    inventory_audit_logs: Mapped[list["InventoryAuditLog"]] = relationship(
        "InventoryAuditLog",
        back_populates="user",
        lazy="selectin",
        cascade="save-update, merge",
        passive_deletes=True,
    )

    pipeline_runs: Mapped[list["PipelineRun"]] = relationship(
        "PipelineRun",
        back_populates="user",
        lazy="selectin",
        cascade="save-update, merge",
        passive_deletes=True,
    )

    # ============================================================
    # ⚙️ Méthodes utilitaires
    # ============================================================

    def is_admin(self) -> bool:
        return self.role == "admin" or self.is_superuser

    def is_manager(self) -> bool:
        return self.role == "manager"

    def deactivate(self) -> None:
        self.is_active = False

    def activate(self) -> None:
        self.is_active = True

    def as_dict(self) -> dict:
        return {
            "id": self.id,
            "email": self.email,
            "full_name": self.full_name,
            "city": self.city,
            "phone": self.phone,
            "role": self.role,
            "is_active": bool(self.is_active),
            "is_superuser": bool(self.is_superuser),
            "last_login": self.last_login.isoformat() if self.last_login else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    # ============================================================
    # 🧾 Représentation
    # ============================================================

    def __repr__(self) -> str:
        return (
            f"<User(id={self.id}, email='{self.email}', "
            f"role='{self.role}', active={self.is_active}, "
            f"superuser={self.is_superuser})>"
        )
