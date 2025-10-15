#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🌦 Modèle : WeatherData (Délice’Go v10.3 Stable ✅)
------------------------------------------------------------
Stocke les données météorologiques quotidiennes issues de l’API OpenWeather.
Utilisé par le pipeline Inpulse-AI Clone pour enrichir les prévisions de ventes.

✅ Aligné ORM ↔ MySQL
✅ Champ `condition` ajouté (compat seed & pipeline)
✅ Cohérence complète avec fetch_weather.py et prepare_dataset.py
============================================================
"""

from __future__ import annotations
import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func, text
from sqlalchemy.orm import Mapped, mapped_column
from backend.db import Base


class WeatherData(Base):
    """
    Table : weather_data
    --------------------
    Contient les relevés météo par jour et par localisation.

    Champs :
      - date : date du relevé
      - location : ville ou site concerné
      - temperature : température moyenne
      - temp_min / temp_max : extrêmes journalières
      - humidity : humidité moyenne (%)
      - rain_mm : précipitations sur 24 h (mm)
      - wind_speed : vitesse moyenne du vent (km/h)
      - weather_desc : description textuelle (ex : "ciel dégagé")
      - condition : mot-clé simplifié (ex : "sunny", "rain", "snow") [compatibilité pipeline]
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
    # 🌦 Colonnes principales
    # ============================================================

    id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        primary_key=True,
        autoincrement=True,
        comment="Identifiant unique du relevé météo",
    )

    # === Données temporelles et géographiques ===
    date: Mapped[sa.Date] = mapped_column(
        sa.Date,
        nullable=False,
        index=True,
        comment="Date du relevé météorologique",
    )

    location: Mapped[str] = mapped_column(
        sa.String(100, collation="utf8mb4_unicode_ci"),
        nullable=False,
        index=True,
        comment="Ville ou site concerné par le relevé",
    )

    # === Données météo principales ===
    temperature: Mapped[float | None] = mapped_column(
        sa.Float,
        nullable=True,
        comment="Température moyenne du jour (°C)",
    )

    temp_min: Mapped[float | None] = mapped_column(
        sa.Float,
        nullable=True,
        comment="Température minimale du jour (°C)",
    )

    temp_max: Mapped[float | None] = mapped_column(
        sa.Float,
        nullable=True,
        comment="Température maximale du jour (°C)",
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
        comment="Précipitations sur 24 h (mm)",
    )

    wind_speed: Mapped[float | None] = mapped_column(
        sa.Float,
        nullable=True,
        comment="Vitesse moyenne du vent (km/h)",
    )

    weather_desc: Mapped[str | None] = mapped_column(
        sa.String(150, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Description textuelle du temps observé (ex : ciel dégagé)",
    )

    condition: Mapped[str | None] = mapped_column(
        sa.String(50, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Condition principale simplifiée (sunny, rain, cloudy, snow...) [compatibilité pipeline]",
    )

    # ============================================================
    # 🕒 Métadonnées
    # ============================================================

    created_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime(timezone=False),
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Date d’enregistrement du relevé dans la base",
    )

    updated_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime(timezone=False),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
        onupdate=text("CURRENT_TIMESTAMP"),
        comment="Date de dernière mise à jour du relevé météo",
    )

    # ============================================================
    # ⚙️ Méthodes utilitaires
    # ============================================================

    def as_dict(self) -> dict:
        """Retourne le relevé météo sous forme de dictionnaire pour API ou export CSV."""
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
    # 🧾 Représentation lisible
    # ============================================================

    def __repr__(self) -> str:
        """Affichage lisible pour logs et debugging."""
        return (
            f"<WeatherData(date={self.date}, location='{self.location}', "
            f"temp={self.temperature}°C, rain={self.rain_mm}mm, "
            f"humidity={self.humidity}%, wind={self.wind_speed}km/h, "
            f"desc='{self.weather_desc}', condition='{self.condition}')>"
        )
