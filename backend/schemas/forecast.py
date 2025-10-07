# -*- coding: utf-8 -*-
"""
============================================================
Schemas Pydantic : Forecast
------------------------------------------------------------
Modèles de sortie et de requête pour les prévisions de ventes.
Utilisés dans les endpoints d’API et le dashboard.
============================================================
"""

from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel, Field


# ============================================================
# 🎯 Modèle de sortie (API / dashboard)
# ============================================================
class ForecastOut(BaseModel):
    id: int = Field(..., description="Identifiant unique de la prévision")
    date: date = Field(..., description="Date de la prévision")
    menu_item: str = Field(..., description="Nom du produit (MenuItem)")
    horizon: int = Field(..., description="Horizon de prévision en jours")
    yhat: float = Field(..., description="Valeur prédite du volume de ventes")
    yhat_lower: Optional[float] = Field(
        None, description="Borne inférieure de l’intervalle de confiance"
    )
    yhat_upper: Optional[float] = Field(
        None, description="Borne supérieure de l’intervalle de confiance"
    )

    class Config:
        from_attributes = True  # autorise la conversion depuis les objets ORM
        json_schema_extra = {
            "example": {
                "id": 101,
                "date": "2025-10-07",
                "menu_item": "Poke Bowl Saumon",
                "horizon": 7,
                "yhat": 125.6,
                "yhat_lower": 110.2,
                "yhat_upper": 140.4,
            }
        }


# ============================================================
# 🔍 Modèle de requête (filtrage / recherche)
# ============================================================
class ForecastQuery(BaseModel):
    start: Optional[date] = Field(
        None, description="Date de début du filtre (inclusif)"
    )
    end: Optional[date] = Field(
        None, description="Date de fin du filtre (inclusif)"
    )
    menu_item: Optional[str] = Field(
        None, description="Nom du produit à filtrer"
    )
    horizon: Optional[int] = Field(
        None, description="Horizon de prévision à filtrer (ex: 7, 14, 30)"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "start": "2025-10-01",
                "end": "2025-10-15",
                "menu_item": "Pizza Margherita",
                "horizon": 7,
            }
        }
