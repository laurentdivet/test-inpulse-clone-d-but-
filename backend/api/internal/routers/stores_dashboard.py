#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🏪 API Internal - Dashboard Multi-Magasins (Phase 1)
------------------------------------------------------------
Vue consolidée et comparaison des performances par magasin :
 - Overview global (tous magasins)
 - KPIs détaillés par magasin
 - Comparaison inter-magasins (benchmark)
 - Alertes stocks par magasin
============================================================
"""

import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func, text, and_, or_, desc
from sqlalchemy.orm import Session

from backend.db import get_db
from backend.models.store import Store
from backend.models.sale import Sale
from backend.models.forecast_detail import ForecastDetail
from backend.models.inventory_item import InventoryItem
from backend.models.pipeline_run import PipelineRun

logger = logging.getLogger("api.internal.stores_dashboard")

router = APIRouter(
    prefix="/api/internal/stores",
    tags=["Stores Dashboard"],
    responses={404: {"description": "Ressource non trouvée"}},
)


# ============================================================
# 1️⃣ Vue d'ensemble de tous les magasins
# ============================================================
@router.get("/overview", summary="Vue consolidée de tous les magasins")
def get_stores_overview(
    db: Session = Depends(get_db),
    include_inactive: bool = Query(False, description="Inclure les magasins inactifs")
):
    """
    Retourne une vue d'ensemble de tous les magasins :
    - Nombre total de magasins actifs
    - Liste des magasins avec KPIs principaux
    - CA global (réel + prévisionnel)
    - Alertes stocks globales
    """
    
    # Récupérer tous les magasins
    query = select(Store)
    if not include_inactive:
        query = query.where(Store.is_active == True)
    
    stores = db.scalars(query).all()
    
    if not stores:
        return {
            "total_stores": 0,
            "active_stores": 0,
            "inactive_stores": 0,
            "global_revenue_today": 0.0,
            "global_forecast_today": 0.0,
            "total_stock_alerts": 0,
            "stores": []
        }
    
    # Date du jour
    today = datetime.now().date()
    yesterday = today - timedelta(days=1)
    
    # CA global (hier)
    global_revenue = db.scalar(
        select(func.sum(Sale.total_amount))
        .where(func.date(Sale.sales_date) == yesterday)
    ) or 0.0
    
    # Prévisions aujourd'hui
    global_forecast = db.scalar(
        select(func.sum(ForecastDetail.predicted_revenue))
        .where(func.date(ForecastDetail.date) == today)
    ) or 0.0
    
    # Alertes stocks globales
    total_alerts = db.scalar(
        select(func.count(InventoryItem.id))
        .where(
            and_(
                InventoryItem.reorder_threshold.isnot(None),
                InventoryItem.quantity < InventoryItem.reorder_threshold
            )
        )
    ) or 0
    
    # Construire les données par magasin
    stores_data = []
    for store in stores:
        # CA hier
        store_revenue = db.scalar(
            select(func.sum(Sale.total_amount))
            .where(
                and_(
                    Sale.store_id == store.id,
                    func.date(Sale.sales_date) == yesterday
                )
            )
        ) or 0.0
        
        # Prévisions aujourd'hui
        store_forecast = db.scalar(
            select(func.sum(ForecastDetail.predicted_revenue))
            .where(
                and_(
                    ForecastDetail.store_id == store.id,
                    func.date(ForecastDetail.date) == today
                )
            )
        ) or 0.0
        
        # Alertes stocks
        store_alerts = db.scalar(
            select(func.count(InventoryItem.id))
            .where(
                and_(
                    InventoryItem.store_id == store.id,
                    InventoryItem.reorder_threshold.isnot(None),
                    InventoryItem.quantity < InventoryItem.reorder_threshold
                )
            )
        ) or 0
        
        # Quantité prévue aujourd'hui
        store_forecast_qty = db.scalar(
            select(func.sum(ForecastDetail.predicted_quantity))
            .where(
                and_(
                    ForecastDetail.store_id == store.id,
                    func.date(ForecastDetail.date) == today
                )
            )
        ) or 0.0
        
        stores_data.append({
            "id": store.id,
            "code": store.code,
            "name": store.name,
            "city": store.city,
            "type": store.store_type,
            "is_active": bool(store.is_active),
            "daily_revenue": round(float(store_revenue), 2),
            "forecast_today": round(float(store_forecast), 2),
            "forecast_qty_today": round(float(store_forecast_qty), 2),
            "forecast_variance_pct": round(
                ((store_forecast - store_revenue) / store_revenue * 100) if store_revenue > 0 else 0.0,
                2
            ),
            "stock_alerts": store_alerts
        })
    
    active_count = sum(1 for s in stores_data if s["is_active"])
    
    return {
        "total_stores": len(stores),
        "active_stores": active_count,
        "inactive_stores": len(stores) - active_count,
        "global_revenue_yesterday": round(float(global_revenue), 2),
        "global_forecast_today": round(float(global_forecast), 2),
        "total_stock_alerts": total_alerts,
        "last_updated": datetime.now().isoformat(),
        "stores": sorted(stores_data, key=lambda x: x["forecast_today"], reverse=True)
    }


# ============================================================
# 2️⃣ KPIs détaillés par magasin
# ============================================================
@router.get("/{store_id}/kpis", summary="KPIs détaillés d'un magasin")
def get_store_kpis(
    store_id: int,
    db: Session = Depends(get_db),
    days: int = Query(7, ge=1, le=90, description="Nombre de jours historiques")
):
    """
    Retourne les KPIs détaillés pour un magasin :
    - CA historique (7/30/90 jours)
    - Prévisions vs Réalisé
    - Marges moyennes
    - Top produits du magasin
    - Alertes stocks du magasin
    """
    
    # Vérifier que le magasin existe
    store = db.get(Store, store_id)
    if not store:
        raise HTTPException(status_code=404, detail=f"Magasin {store_id} introuvable")
    
    # Période d'analyse
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=days)
    
    # CA sur la période
    total_revenue = db.scalar(
        select(func.sum(Sale.total_amount))
        .where(
            and_(
                Sale.store_id == store_id,
                func.date(Sale.sales_date).between(start_date, end_date)
            )
        )
    ) or 0.0
    
    # Prévisions sur la période
    total_forecast = db.scalar(
        select(func.sum(ForecastDetail.predicted_revenue))
        .where(
            and_(
                ForecastDetail.store_id == store_id,
                func.date(ForecastDetail.date).between(start_date, end_date)
            )
        )
    ) or 0.0
    
    # CA moyen par jour
    avg_daily_revenue = float(total_revenue) / days if days > 0 else 0.0
    
    # Top 5 produits du magasin
    top_products = db.execute(
        select(
            ForecastDetail.menu_item_id,
            func.sum(ForecastDetail.predicted_revenue).label("total_revenue"),
            func.sum(ForecastDetail.predicted_quantity).label("total_qty")
        )
        .where(
            and_(
                ForecastDetail.store_id == store_id,
                func.date(ForecastDetail.date).between(start_date, end_date)
            )
        )
        .group_by(ForecastDetail.menu_item_id)
        .order_by(desc("total_revenue"))
        .limit(5)
    ).all()
    
    # Évolution journalière CA
    daily_evolution = db.execute(
        select(
            func.date(Sale.sales_date).label("date"),
            func.sum(Sale.total_amount).label("revenue")
        )
        .where(
            and_(
                Sale.store_id == store_id,
                func.date(Sale.sales_date).between(start_date, end_date)
            )
        )
        .group_by(func.date(Sale.sales_date))
        .order_by(func.date(Sale.sales_date))
    ).all()
    
    # Alertes stocks
    stock_alerts = db.scalars(
        select(InventoryItem)
        .where(
            and_(
                InventoryItem.store_id == store_id,
                InventoryItem.reorder_threshold.isnot(None),
                InventoryItem.quantity < InventoryItem.reorder_threshold
            )
        )
    ).all()
    
    # Valorisation stock totale
    stock_value = db.scalar(
        select(func.sum(InventoryItem.quantity * InventoryItem.unit_price))
        .where(InventoryItem.store_id == store_id)
    ) or 0.0
    
    return {
        "store": {
            "id": store.id,
            "code": store.code,
            "name": store.name,
            "city": store.city,
            "type": store.store_type
        },
        "period": {
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat(),
            "days": days
        },
        "revenue": {
            "total": round(float(total_revenue), 2),
            "average_daily": round(avg_daily_revenue, 2),
            "forecast_total": round(float(total_forecast), 2),
            "variance_pct": round(
                ((total_forecast - total_revenue) / total_revenue * 100) if total_revenue > 0 else 0.0,
                2
            )
        },
        "top_products": [
            {
                "menu_item_id": p.menu_item_id,
                "revenue": round(float(p.total_revenue or 0), 2),
                "quantity": round(float(p.total_qty or 0), 2)
            }
            for p in top_products
        ],
        "daily_evolution": [
            {
                "date": str(d.date),
                "revenue": round(float(d.revenue or 0), 2)
            }
            for d in daily_evolution
        ],
        "inventory": {
            "total_value": round(float(stock_value), 2),
            "alerts_count": len(stock_alerts),
            "alerts": [
                {
                    "id": item.id,
                    "name": item.name,
                    "quantity": float(item.quantity),
                    "threshold": float(item.reorder_threshold or 0),
                    "unit": item.unit
                }
                for item in stock_alerts[:10]  # Limiter à 10 alertes
            ]
        }
    }


# ============================================================
# 3️⃣ Comparaison inter-magasins (Benchmark)
# ============================================================
@router.get("/comparison", summary="Comparaison des performances entre magasins")
def compare_stores(
    db: Session = Depends(get_db),
    days: int = Query(7, ge=1, le=90, description="Période de comparaison"),
    metric: str = Query("revenue", description="Métrique : revenue, forecast_accuracy, stock_rotation")
):
    """
    Compare les performances de tous les magasins actifs :
    - CA par magasin
    - Précision des prévisions
    - Rotation des stocks
    - Ranking des magasins
    """
    
    # Période d'analyse
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=days)
    
    # Récupérer magasins actifs
    stores = db.scalars(select(Store).where(Store.is_active == True)).all()
    
    comparison_data = []
    
    for store in stores:
        # CA réel
        revenue = db.scalar(
            select(func.sum(Sale.total_amount))
            .where(
                and_(
                    Sale.store_id == store.id,
                    func.date(Sale.sales_date).between(start_date, end_date)
                )
            )
        ) or 0.0
        
        # Prévisions
        forecast = db.scalar(
            select(func.sum(ForecastDetail.predicted_revenue))
            .where(
                and_(
                    ForecastDetail.store_id == store.id,
                    func.date(ForecastDetail.date).between(start_date, end_date)
                )
            )
        ) or 0.0
        
        # Accuracy
        accuracy = 100.0 - abs((forecast - revenue) / revenue * 100) if revenue > 0 else 0.0
        
        # Valorisation stock
        stock_value = db.scalar(
            select(func.sum(InventoryItem.quantity * InventoryItem.unit_price))
            .where(InventoryItem.store_id == store.id)
        ) or 0.0
        
        # Rotation stock (CA / Stock moyen)
        stock_rotation = (float(revenue) / float(stock_value)) if stock_value > 0 else 0.0
        
        comparison_data.append({
            "store_id": store.id,
            "store_name": store.name,
            "city": store.city,
            "revenue": round(float(revenue), 2),
            "forecast": round(float(forecast), 2),
            "forecast_accuracy": round(accuracy, 2),
            "stock_value": round(float(stock_value), 2),
            "stock_rotation": round(stock_rotation, 2)
        })
    
    # Trier selon la métrique choisie
    if metric == "revenue":
        comparison_data.sort(key=lambda x: x["revenue"], reverse=True)
    elif metric == "forecast_accuracy":
        comparison_data.sort(key=lambda x: x["forecast_accuracy"], reverse=True)
    elif metric == "stock_rotation":
        comparison_data.sort(key=lambda x: x["stock_rotation"], reverse=True)
    
    # Ajouter ranking
    for idx, store in enumerate(comparison_data, start=1):
        store["rank"] = idx
    
    # Calculer moyennes
    avg_revenue = sum(s["revenue"] for s in comparison_data) / len(comparison_data) if comparison_data else 0.0
    avg_accuracy = sum(s["forecast_accuracy"] for s in comparison_data) / len(comparison_data) if comparison_data else 0.0
    
    return {
        "period": {
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat(),
            "days": days
        },
        "metric": metric,
        "averages": {
            "revenue": round(avg_revenue, 2),
            "forecast_accuracy": round(avg_accuracy, 2)
        },
        "stores_count": len(comparison_data),
        "ranking": comparison_data
    }


# ============================================================
# 4️⃣ Historique d'un magasin (évolution temporelle)
# ============================================================
@router.get("/{store_id}/history", summary="Historique détaillé d'un magasin")
def get_store_history(
    store_id: int,
    db: Session = Depends(get_db),
    days: int = Query(30, ge=7, le=365, description="Nombre de jours")
):
    """
    Retourne l'historique complet d'un magasin :
    - CA jour par jour
    - Prévisions vs Réalisé
    - Alertes stocks historiques
    """
    
    store = db.get(Store, store_id)
    if not store:
        raise HTTPException(status_code=404, detail=f"Magasin {store_id} introuvable")
    
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=days)
    
    # Évolution journalière
    daily_data = db.execute(
        text("""
            SELECT 
                DATE(s.sales_date) as date,
                COALESCE(SUM(s.total_amount), 0) as revenue,
                COALESCE(
                    (SELECT SUM(fd.predicted_revenue) 
                     FROM forecast_details fd 
                     WHERE fd.store_id = :store_id 
                     AND DATE(fd.date) = DATE(s.sales_date)), 
                    0
                ) as forecast
            FROM sales s
            WHERE s.store_id = :store_id
            AND DATE(s.sales_date) BETWEEN :start_date AND :end_date
            GROUP BY DATE(s.sales_date)
            ORDER BY DATE(s.sales_date) ASC
        """),
        {"store_id": store_id, "start_date": start_date, "end_date": end_date}
    ).mappings().all()
    
    return {
        "store": {
            "id": store.id,
            "name": store.name,
            "city": store.city
        },
        "period": {
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat(),
            "days": days
        },
        "history": [
            {
                "date": str(row["date"]),
                "revenue": round(float(row["revenue"] or 0), 2),
                "forecast": round(float(row["forecast"] or 0), 2),
                "variance": round(float(row["forecast"] or 0) - float(row["revenue"] or 0), 2)
            }
            for row in daily_data
        ]
    }


# ============================================================
# 5️⃣ Liste simple des magasins
# ============================================================
@router.get("", summary="Liste de tous les magasins")
def list_stores(
    db: Session = Depends(get_db),
    include_inactive: bool = Query(False, description="Inclure les magasins inactifs")
):
    """Retourne la liste simple de tous les magasins."""
    
    query = select(Store)
    if not include_inactive:
        query = query.where(Store.is_active == True)
    
    stores = db.scalars(query).all()
    
    return {
        "count": len(stores),
        "stores": [store.as_dict() for store in stores]
    }
