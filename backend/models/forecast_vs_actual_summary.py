#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📊 Modèle : ForecastVsActualSummary (v11.0)
------------------------------------------------------------
Vue agrégée des performances prévision vs ventes.
============================================================
"""
from __future__ import annotations
import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column
from backend.db import Base


class ForecastVsActualSummary(Base):
    """
    Vue SQL : forecast_vs_actual_summary
    ------------------------------------
    Indicateurs globaux par magasin et version de modèle :
     - avg_ape_percent, avg_bias_percent
     - total_forecast, total_actual
     - total_abs_error, total_bias_percent
    """

    __tablename__ = "forecast_vs_actual_summary"

    store_id: Mapped[int] = mapped_column(sa.BigInteger, primary_key=True)
    model_version: Mapped[str] = mapped_column(sa.String(50), primary_key=True)
    total_records: Mapped[int] = mapped_column(sa.Integer)
    avg_ape_percent: Mapped[float] = mapped_column(sa.Float)
    avg_bias_percent: Mapped[float] = mapped_column(sa.Float)
    total_abs_error: Mapped[float] = mapped_column(sa.Float)
    total_forecast: Mapped[float] = mapped_column(sa.Float)
    total_actual: Mapped[float] = mapped_column(sa.Float)
    total_bias_percent: Mapped[float] = mapped_column(sa.Float)
    last_update: Mapped[str] = mapped_column(sa.DateTime)
