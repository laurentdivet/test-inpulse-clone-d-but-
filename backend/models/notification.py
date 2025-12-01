#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📬 Modèle : Notification (Délice’Go v15.5 STABLE — ORM FIX)
------------------------------------------------------------
Compatibilité totale :
 - MySQL (ENUM, JSON, timezone)
 - SQLite (pytest)
 - SQLAlchemy 2.0
============================================================
"""

from __future__ import annotations

from datetime import datetime
from typing import Optional, Dict, Any
from enum import Enum as PyEnum

import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.core.database import Base


# ============================================================
# ENUMS PYTHON (stockés en DB via SQLAlchemy Enum)
# ============================================================

class NotificationType(PyEnum):
    STOCK_CRITICAL = "STOCK_CRITICAL"
    STOCK_WARNING = "STOCK_WARNING"
    PURCHASE_URGENT = "PURCHASE_URGENT"
    PURCHASE_LATE = "PURCHASE_LATE"
    RECEPTION_VARIANCE = "RECEPTION_VARIANCE"
    FORECAST_QUALITY = "FORECAST_QUALITY"
    FORECAST_DRIFT = "FORECAST_DRIFT"
    SUPPLIER_ISSUE = "SUPPLIER_ISSUE"


class NotificationPriority(PyEnum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class NotificationStatus(PyEnum):
    UNREAD = "UNREAD"
    READ = "READ"
    ARCHIVED = "ARCHIVED"
    DISMISSED = "DISMISSED"


# ============================================================
# Modèle ORM
# ============================================================

class Notification(Base):
    __tablename__ = "notifications"
    __module__ = "backend.models.notification"

    # ============================================================
    # Identité
    # ============================================================

    id: Mapped[int] = mapped_column(
        sa.Integer,
        primary_key=True,
        autoincrement=True,
    )

    type: Mapped[str] = mapped_column(
        sa.Enum(NotificationType, name="notification_type_enum"),
        nullable=False,
        comment="Type de notification"
    )

    priority: Mapped[str] = mapped_column(
        sa.Enum(NotificationPriority, name="notification_priority_enum"),
        nullable=False,
        server_default=sa.text("'MEDIUM'"),
        comment="Priorité"
    )

    status: Mapped[str] = mapped_column(
        sa.Enum(NotificationStatus, name="notification_status_enum"),
        nullable=False,
        server_default=sa.text("'UNREAD'"),
        comment="Statut"
    )

    # ============================================================
    # Contenu
    # ============================================================

    title: Mapped[str] = mapped_column(
        sa.String(255),
        nullable=False,
        comment="Titre"
    )

    message: Mapped[str] = mapped_column(
        sa.Text,
        nullable=False,
        comment="Message détaillé"
    )

    # ============================================================
    # Cibles / contexte
    # ============================================================

    store_id: Mapped[Optional[int]] = mapped_column(
        sa.Integer,
        nullable=True,
        comment="Magasin concerné"
    )

    user_id: Mapped[Optional[int]] = mapped_column(
        sa.Integer,
        nullable=True,
        comment="Utilisateur concerné"
    )

    context_data: Mapped[Optional[Dict[str, Any]]] = mapped_column(
        sa.JSON,
        nullable=True,
        comment="Informations contextuelles (ingredient_id, order_id, etc.)"
    )

    # ============================================================
    # Dates
    # ============================================================

    read_at: Mapped[Optional[datetime]] = mapped_column(
        sa.DateTime(timezone=True),
        nullable=True,
        comment="Date de lecture"
    )

    archived_at: Mapped[Optional[datetime]] = mapped_column(
        sa.DateTime(timezone=True),
        nullable=True,
        comment="Date d'archivage"
    )

    dismissed_at: Mapped[Optional[datetime]] = mapped_column(
        sa.DateTime(timezone=True),
        nullable=True,
        comment="Date de rejet"
    )

    expires_at: Mapped[Optional[datetime]] = mapped_column(
        sa.DateTime(timezone=True),
        nullable=True,
        comment="Expiration de la notification"
    )

    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True),
        nullable=False,
        server_default=sa.func.current_timestamp(),
        comment="Date de création"
    )

    updated_at: Mapped[Optional[datetime]] = mapped_column(
        sa.DateTime(timezone=True),
        nullable=True,
        onupdate=datetime.now,
        comment="Date de mise à jour"
    )

    # ============================================================
    # Méthodes
    # ============================================================

    # -- États
    def mark_as_read(self) -> None:
        self.status = NotificationStatus.READ.value
        self.read_at = datetime.now()

    def archive(self) -> None:
        self.status = NotificationStatus.ARCHIVED.value
        self.archived_at = datetime.now()

    def dismiss(self) -> None:
        self.status = NotificationStatus.DISMISSED.value
        self.dismissed_at = datetime.now()

    def is_expired(self) -> bool:
        return bool(self.expires_at and datetime.now() > self.expires_at)

    def is_unread(self) -> bool:
        return self.status == NotificationStatus.UNREAD.value

    # -- Sérialisation
    def as_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "type": self.type.value,
            "priority": self.priority.value,
            "status": self.status.value,
            "title": self.title,
            "message": self.message,
            "store_id": self.store_id,
            "user_id": self.user_id,
            "context_data": self.context_data,
            "read_at": self.read_at.isoformat() if self.read_at else None,
            "archived_at": self.archived_at.isoformat() if self.archived_at else None,
            "dismissed_at": self.dismissed_at.isoformat() if self.dismissed_at else None,
            "expires_at": self.expires_at.isoformat() if self.expires_at else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "is_expired": self.is_expired(),
            "is_unread": self.is_unread(),
        }

    def __repr__(self) -> str:
        return (
            f"<Notification id={self.id} "
            f"type={self.type.value} priority={self.priority.value} "
            f"status={self.status.value}>"
        )
