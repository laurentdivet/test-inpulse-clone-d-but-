#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
Modèle : DeliverySlot
------------------------------------------------------------
Créneaux de livraison disponibles pour les clients.
============================================================
"""

from __future__ import annotations
from datetime import date, time
import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.db import Base


class DeliverySlot(Base):
    __tablename__ = "delivery_slots"
    __table_args__ = (
        sa.Index("ix_deliveryslot_date", "date"),
        sa.Index("ix_deliveryslot_available", "available"),
        {"mysql_engine": "InnoDB", "mysql_collate": "utf8mb4_unicode_ci"},
    )

    id: Mapped[int] = mapped_column(mysql.BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    date: Mapped[date] = mapped_column(sa.Date, nullable=False)
    start_time: Mapped[time] = mapped_column(sa.Time, nullable=False)
    end_time: Mapped[time] = mapped_column(sa.Time, nullable=False)
    max_orders: Mapped[int] = mapped_column(sa.Integer, nullable=False, server_default=sa.text("10"))
    available: Mapped[bool] = mapped_column(
        sa.Boolean(create_constraint=False).with_variant(mysql.TINYINT(1), "mysql"),
        nullable=False,
        server_default=sa.text("1"),
    )

    orders: Mapped[list["CustomerOrder"]] = relationship("CustomerOrder", back_populates="delivery_slot")

    def __repr__(self):
        return f"<DeliverySlot(id={self.id}, date={self.date}, start={self.start_time}, available={self.available})>"
