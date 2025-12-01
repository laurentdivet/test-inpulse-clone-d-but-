#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🔐 Modèle : UserPermission (Délice’Go v14.x)
------------------------------------------------------------
Permissions granulaires :
 - feature_name
 - can_view / can_edit / can_delete
 - FK user_id
============================================================
"""

from __future__ import annotations

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.core.database import Base


class UserPermission(Base):
    """
    Table : user_permissions
    Permissions granulaires par utilisateur.
    """

    __tablename__ = "user_permissions"
    __module__ = "backend.models.user_permissions"

    __table_args__ = (
        sa.UniqueConstraint("user_id", "feature_name", name="uq_user_feature_permission"),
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

    feature_name: Mapped[str] = mapped_column(
        sa.String(100),
        nullable=False,
        index=True,
        comment="Ex : inventory, purchases, forecasts, dashboard",
    )

    can_view: Mapped[bool] = mapped_column(
        mysql.TINYINT(1),
        nullable=False,
        server_default=sa.text("1"),
    )

    can_edit: Mapped[bool] = mapped_column(
        mysql.TINYINT(1),
        nullable=False,
        server_default=sa.text("0"),
    )

    can_delete: Mapped[bool] = mapped_column(
        mysql.TINYINT(1),
        nullable=False,
        server_default=sa.text("0"),
    )

    # Relation utilisateur
    user: Mapped["User"] = relationship(
        "User",
        backref="permissions",
        lazy="selectin",
    )

    def __repr__(self):
        return (
            f"<UserPermission(user={self.user_id}, feature={self.feature_name}, "
            f"view={self.can_view}, edit={self.can_edit}, delete={self.can_delete})>"
        )
