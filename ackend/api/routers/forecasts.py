#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📈 Router : Forecasts API (v10.8.4 stable)
------------------------------------------------------------
Retourne les prévisions agrégées (SalesForecast)
en se basant sur la table ForecastDetail si forecast_date
n'existe pas dans SalesForecast.
============================================================
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from backend.db import get_db
from backend.models.sales_forecast import SalesForecast
from backend.models.forecast_detail import ForecastDetail
from backend.models.menu_item import MenuItem
from backend.models.store import Store

router = APIRouter()


@router.get("/", tags=["forecasts"])
def list_forecasts(
    db: Session = Depends(get_db),
    limit: int = Query(50, ge=1, le=500),
):
    """
    Retourne les prévisions agrégées les plus récentes,
    même si la table SalesForecast ne contient pas de champ 'forecast_date'.
    """

    # Vérifie si SalesForecast a un champ 'forecast_date'
    has_forecast_date = hasattr(SalesForecast, "forecast_date")

    if has_forecast_date:
        # Cas classique : champ forecast_date disponible
        query = (
            db.query(
                SalesForecast.id,
                MenuItem.name.label("menu_item_name"),
                Store.name.label("store_name"),
                SalesForecast.forecast_date.label("forecast_date"),
                SalesForecast.predicted_sales,
            )
            .join(MenuItem, SalesForecast.menu_item_id == MenuItem.id)
            .join(Store, SalesForecast.store_id == Store.id)
            .order_by(SalesForecast.forecast_date.desc())
            .limit(limit)
        )
    else:
        # Cas alternatif : on agrège via ForecastDetail
        query = (
            db.query(
                SalesForecast.id,
                MenuItem.name.label("menu_item_name"),
                Store.name.label("store_name"),
                func.max(ForecastDetail.detail_date).label("forecast_date"),
                func.sum(ForecastDetail.predicted_value).label("predicted_sales"),
            )
            .join(MenuItem, SalesForecast.menu_item_id == MenuItem.id)
            .join(Store, SalesForecast.store_id == Store.id)
            .join(ForecastDetail, ForecastDetail.forecast_id == SalesForecast.id)
            .group_by(SalesForecast.id, MenuItem.name, Store.name)
            .order_by(func.max(ForecastDetail.detail_date).desc())
            .limit(limit)
        )

    results = query.all()

    # Formatage de sortie JSON uniforme
    return [
        {
            "id": r.id,
            "menu_item_name": r.menu_item_name,
            "store_name": r.store_name,
            "forecast_date": str(r.forecast_date) if r.forecast_date else None,
            "predicted_sales": float(r.predicted_sales or 0),
        }
        for r in results
    ]
