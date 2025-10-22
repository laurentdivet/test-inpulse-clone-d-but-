#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🧮 Modèle : ForecastVsActualView (v11.0 Stable ✅)
------------------------------------------------------------
Vue SQL : forecast_vs_actual_view
Compare les prévisions XGBoost aux ventes réelles
pour chaque combinaison (jour, magasin, produit).
============================================================
"""

from __future__ import annotations
import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column
from backend.db import Base


class ForecastVsActualView(Base):
    """
    ============================================================
    Vue SQL : forecast_vs_actual_view
    ------------------------------------------------------------
    Colonnes :
      • day            → Date de la prévision
      • store_id       → Identifiant du magasin
      • menu_item_id   → Identifiant du produit (MenuItem)
      • model_version  → Version du modèle XGBoost utilisée
      • forecast_qty   → Quantité prévue
      • actual_qty     → Quantité réellement vendue
      • abs_error      → |Prévu - Réel|
      • ape_percent    → Erreur relative moyenne (%)
      • last_update    → Date de dernière mise à jour
    ============================================================
    """

    __tablename__ = "forecast_vs_actual_view"
    __table_args__ = {"info": {"read_only": True}}

    # --- Clés primaires combinées (date + magasin + produit)
    day: Mapped[sa.Date] = mapped_column(sa.Date, primary_key=True)
    store_id: Mapped[int] = mapped_column(sa.BigInteger, primary_key=True)
    menu_item_id: Mapped[int] = mapped_column(sa.BigInteger, primary_key=True)

    # --- Métadonnées prévisionnelles
    model_version: Mapped[str | None] = mapped_column(sa.String(50), nullable=True)
    forecast_qty: Mapped[float | None] = mapped_column(sa.Float, nullable=True)
    actual_qty: Mapped[float | None] = mapped_column(sa.Float, nullable=True)
    abs_error: Mapped[float | None] = mapped_column(sa.Float, nullable=True)
    ape_percent: Mapped[float | None] = mapped_column(sa.Float, nullable=True)
    last_update: Mapped[sa.DateTime | None] = mapped_column(sa.DateTime, nullable=True)

    # --- Représentation lisible
    def __repr__(self) -> str:
        return (
            f"<ForecastVsActualView day={self.day} store={self.store_id} "
            f"item={self.menu_item_id} forecast={self.forecast_qty} actual={self.actual_qty}>"
        )
