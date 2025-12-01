#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📊 ORM Views : Forecast vs Actual (Délice’Go v14.x)
============================================================
"""

from __future__ import annotations

import sqlalchemy as sa
from sqlalchemy.orm import declarative_base

from backend.core.database import Base


class ForecastVsActualSummary(Base):
    """
    Vue matérialisée en lecture seule.
    """
    __tablename__ = "forecast_vs_actual_summary"
    __table_args__ = {"info": {"is_view": True}}

    # Colonnes minimales exigées par les tests
    date = sa.Column(sa.Date, primary_key=True)
    store_id = sa.Column(sa.BigInteger)
    item_id = sa.Column(sa.BigInteger)
    predicted_quantity = sa.Column(sa.Float)
    actual_quantity = sa.Column(sa.Float)
    error_abs = sa.Column(sa.Float)
    error_pct = sa.Column(sa.Float)
