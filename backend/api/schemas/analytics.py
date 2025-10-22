#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📊 Schémas Pydantic : Analytics (v11.0 Stable ✅)
------------------------------------------------------------
Contient les structures de réponse pour les vues SQL
 - forecast_vs_actual_view
 - forecast_vs_actual_summary
------------------------------------------------------------
Utilisé par :
 - /analytics/forecast-vs-actual
 - /analytics/forecast-summary
============================================================
"""

from __future__ import annotations
from datetime import date, datetime
from pydantic import BaseModel, Field


# ============================================================
# 🧮 Schéma : ForecastVsActualOut
# ------------------------------------------------------------
# Vue détaillée : comparaison prévision ↔ ventes réelles
# ============================================================
class ForecastVsActualOut(BaseModel):
    """
    ============================================================
    🧮 Schéma : ForecastVsActualOut (v11.0 Stable ✅)
    ------------------------------------------------------------
    Représente une ligne détaillée de la vue SQL
    `forecast_vs_actual_view`, comparant les prévisions XGBoost
    aux ventes réelles pour chaque combinaison :
    (jour, magasin, produit, version du modèle)
    ============================================================
    """

    day: date = Field(..., description="Date cible de la prévision", examples=["2025-10-19"])
    store_id: int = Field(..., description="Identifiant du magasin concerné", examples=[1])
    menu_item_id: int = Field(..., description="Identifiant du produit (menu item)", examples=[12])
    model_version: str = Field(..., description="Version du modèle XGBoost utilisée", examples=["v1.2"])

    forecast_qty: float | None = Field(
        None, description="Quantité prévue par le modèle (unités)", examples=[42.0]
    )
    actual_qty: float | None = Field(
        None, description="Quantité réellement vendue (unités)", examples=[37.0]
    )
    abs_error: float | None = Field(
        None, description="Erreur absolue : |Prévu - Réel|", examples=[5.0]
    )
    ape_percent: float | None = Field(
        None, description="Erreur absolue en pourcentage (APE)", examples=[13.5]
    )
    last_update: datetime | None = Field(
        None, description="Dernière mise à jour de la prévision", examples=["2025-10-19T07:15:00"]
    )

    class Config:
        from_attributes = True  # Compatibilité ORM SQLAlchemy (ex-orm_mode)


# ============================================================
# 📈 Schéma : ForecastVsActualSummaryOut
# ------------------------------------------------------------
# Vue agrégée : performances globales par magasin et modèle
# ============================================================
class ForecastVsActualSummaryOut(BaseModel):
    """
    ============================================================
    📈 Schéma : ForecastVsActualSummaryOut (v11.0 Stable ✅)
    ------------------------------------------------------------
    Représente une ligne issue de la vue SQL
    `forecast_vs_actual_summary`, calculée à partir de
    `forecast_vs_actual_view`.
    ============================================================
    """

    store_id: int = Field(
        ..., description="Identifiant du magasin concerné", examples=[1]
    )
    model_version: str = Field(
        ..., description="Version du modèle XGBoost (ex: v1.2, v1.3)", examples=["v1.2"]
    )
    total_records: int = Field(
        ..., description="Nombre total de lignes agrégées (jour/produit)", examples=[450]
    )

    avg_ape_percent: float | None = Field(
        None,
        description="MAPE moyen (erreur absolue moyenne en pourcentage)",
        examples=[12.45],
    )
    avg_bias_percent: float | None = Field(
        None,
        description="Biais moyen du modèle (positif = surestime, négatif = sous-estime)",
        examples=[-3.2],
    )
    total_abs_error: float | None = Field(
        None, description="Somme totale des erreurs absolues (unités)", examples=[185.7]
    )
    total_forecast: float | None = Field(
        None, description="Quantité totale prévue (unités)", examples=[1520.0]
    )
    total_actual: float | None = Field(
        None, description="Quantité totale réellement vendue (unités)", examples=[1590.0]
    )
    total_bias_percent: float | None = Field(
        None, description="Biais global (%) sur la période", examples=[-4.3]
    )
    last_update: datetime | None = Field(
        None,
        description="Dernière date de mise à jour dans la vue SQL",
        examples=["2025-10-19T07:15:00"],
    )

    class Config:
        from_attributes = True  # Active la compatibilité ORM avec SQLAlchemy
