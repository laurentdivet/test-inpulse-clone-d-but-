#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🏪🔐 Modèle : UserStoreAccess (Délice’Go v14.x)
------------------------------------------------------------
Contrôle d’accès multi-magasins :
 - user_id
 - store_id
 - rôle local
============================================================
"""

from __future__ import annotations

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.core.database import Base


class UserStoreAccess(Base):
    """
    Table pivot utilisateur ↔ magasin.
    """

    __tablename__ = "user_store_access"
    __module__ = "backend.models.user_store_access"

    __table_args__ = (
        sa.UniqueConstraint("user_id", "store_id", name="uq_user_store_access"),
        {
            "mysql_engine": "InnoDB",
            "mysql_charset": "utf8mb4",
            "mysql_collate": "utf8mb4_unicode_ci",
        },
    )

    id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        primary_key=True,
        autoincrement=True,
    )

    user_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    store_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("stores.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    local_role: Mapped[str] = mapped_column(
        sa.Enum("viewer", "editor", "manager", name="store_local_role_enum"),
        nullable=False,
        server_default=sa.text("'viewer'"),
    )

    # Relations ORM
    user: Mapped["User"] = relationship("User", backref="store_access", lazy="selectin")
    store: Mapped["Store"] = relationship("Store", backref="user_access", lazy="selectin")

    def __repr__(self):
        return (
            f"<UserStoreAccess(user={self.user_id}, store={self.store_id}, "
            f"role={self.local_role})>"
        )
