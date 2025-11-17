#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🌦 Modèle : WeatherData (Délice’Go v14.x Stable)
------------------------------------------------------------
Stockage des données météorologiques quotidiennes utilisées
par le pipeline de prévisions Délice’Go.

✔ Compatible avec fetch_weather.py & prepare_dataset.py  
✔ Compatible Alembic (autogenerate)  
✔ Compatible validate_schema (types & contraintes alignés)
============================================================
"""

from __future__ import annotations

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func, text
from sqlalchemy.orm import Mapped, mapped_column

# ✅ Base ORM UNIQUE du projet
from backend.core.database import Base


class WeatherData(Base):
    """
    Table : weather_data
    --------------------
    Relevés météo journaliers pour enrichir les prévisions.
    Un relevé unique par (date + location).
    """

    __tablename__ = "weather_data"
    __module__ = "backend.models.weather_data"

    __table_args__ = (
        sa.UniqueConstraint("date", "location", name="uq_weather_date_location"),
        sa.Index("ix_weather_date", "date"),
        sa.Index("ix_weather_location", "location"),
        {
            "mysql_engine": "InnoDB",
            "mysql_charset": "utf8mb4",
            "mysql_collate": "utf8mb4_unicode_ci",
        },
    )

    # ============================================================
    # 🔑 Identifiant unique
    # ============================================================

    id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        primary_key=True,
        autoincrement=True,
        comment="Identifiant unique du relevé météo",
    )

    # ============================================================
    # 🗓 Date & lieu
    # ============================================================

    date: Mapped[sa.Date] = mapped_column(
        sa.Date,
        nullable=False,
        index=True,
        comment="Date du relevé",
    )

    location: Mapped[str] = mapped_column(
        sa.String(100),
        nullable=False,
        index=True,
        comment="Ville / localisation",
    )

    # ============================================================
    # 🌡 Variables météo
    # ============================================================

    temperature: Mapped[float | None] = mapped_column(
        sa.Float,
        nullable=True,
        comment="Température moyenne (°C)",
    )

    temp_min: Mapped[float | None] = mapped_column(
        sa.Float,
        nullable=True,
        comment="Température minimale (°C)",
    )

    temp_max: Mapped[float | None] = mapped_column(
        sa.Float,
        nullable=True,
        comment="Température maximale (°C)",
    )

    humidity: Mapped[float | None] = mapped_column(
        sa.Float,
        nullable=True,
        comment="Humidité moyenne (%)",
    )

    rain_mm: Mapped[float | None] = mapped_column(
        sa.Float,
        nullable=True,
        server_default=text("0.0"),
        comment="Précipitations journalières (mm)",
    )

    wind_speed: Mapped[float | None] = mapped_column(
        sa.Float,
        nullable=True,
        comment="Vitesse moyenne du vent (km/h)",
    )

    weather_desc: Mapped[str | None] = mapped_column(
        sa.String(150),
        nullable=True,
        comment="Description du temps (ex: ciel dégagé)",
    )

    condition: Mapped[str | None] = mapped_column(
        sa.String(50),
        nullable=True,
        comment="Condition simplifiée (sunny, rain...) pour le pipeline",
    )

    # ============================================================
    # 🕒 Métadonnées
    # ============================================================

    created_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime(timezone=False),
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Date d'enregistrement",
    )

    updated_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime(timezone=False),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
        onupdate=text("CURRENT_TIMESTAMP"),
        comment="Date de mise à jour",
    )

    # ============================================================
    # ⚙️ Conversion dict (API, CSV, ML)
    # ============================================================

    def as_dict(self) -> dict:
        return {
            "id": self.id,
            "date": self.date.isoformat() if self.date else None,
            "location": self.location,
            "temperature": float(self.temperature or 0.0),
            "temp_min": float(self.temp_min or 0.0),
            "temp_max": float(self.temp_max or 0.0),
            "humidity": float(self.humidity or 0.0),
            "rain_mm": float(self.rain_mm or 0.0),
            "wind_speed": float(self.wind_speed or 0.0),
            "weather_desc": self.weather_desc,
            "condition": self.condition,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    # ============================================================
    # 🧾 Représentation pour logs
    # ============================================================

    def __repr__(self) -> str:
        return (
            f"<WeatherData(date={self.date}, location='{self.location}', "
            f"temp={self.temperature}, rain={self.rain_mm}, "
            f"humidity={self.humidity}, wind={self.wind_speed}, "
            f"desc='{self.weather_desc}', condition='{self.condition}')>"
        )
