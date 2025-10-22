#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🔮 API Endpoints : /api/forecasts (Délice'Go v11.0 ✅)
------------------------------------------------------------
Expose les prévisions de ventes avec analyses avancées :
 - Filtrage par store, date, menu_item, customer
 - Comparaison prévisions vs ventes réelles (CustomerOrderItem)
 - Analyses produit/client enrichies
 - Indicateurs de performance du pipeline ML

Dépendances :
 - SalesForecast → prévisions agrégées
 - CustomerOrderItem → ventes réelles e-commerce
 - Order → ventes internes
 - PipelineRun → métadonnées du pipeline ML
============================================================
"""

from __future__ import annotations
from datetime import date, datetime, timedelta
from typing import Optional, List
from decimal import Decimal

from fastapi import APIRouter, Depends, Query, HTTPException, status
from sqlalchemy import select, func, and_, or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Session, selectinload

from backend.db import get_db  # Adapter selon votre setup
from backend.models.sales_forecast import SalesForecast
from backend.models.customer_order_item import CustomerOrderItem
from backend.models.customer_order import CustomerOrder
from backend.models.order_item import OrderItem
from backend.models.order import Order
from backend.models.pipeline_run import PipelineRun
from backend.models.menu_item import MenuItem
from backend.models.store import Store
from backend.models.customer import Customer

# ============================================================
# 🔧 Configuration du Router
# ============================================================

router = APIRouter(
    prefix="/api/forecasts",
    tags=["Forecasts & Analytics"],
)


# ============================================================
# 📊 Schémas Pydantic (Response Models)
# ============================================================

from pydantic import BaseModel, Field


class ForecastResponse(BaseModel):
    """Réponse API pour une prévision individuelle."""
    
    id: int
    store_id: Optional[int]
    store_name: Optional[str]
    menu_item_id: Optional[int]
    menu_item_name: Optional[str]
    pipeline_run_id: Optional[int]
    date: str
    predicted_quantity: float
    predicted_revenue: float
    confidence: float
    forecast_horizon: int
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True


class ForecastVsActualResponse(BaseModel):
    """Comparaison prévision vs réel pour un produit/date."""
    
    date: str
    menu_item_id: int
    menu_item_name: str
    store_id: Optional[int]
    store_name: Optional[str]
    
    # Prévisions
    predicted_quantity: float
    predicted_revenue: float
    confidence: float
    
    # Réel (CustomerOrderItem + OrderItem)
    actual_quantity_ecommerce: int
    actual_revenue_ecommerce: float
    actual_quantity_internal: int
    actual_revenue_internal: float
    actual_quantity_total: int
    actual_revenue_total: float
    
    # Écart
    quantity_variance: float  # (réel - prévu)
    quantity_variance_pct: float  # %
    revenue_variance: float
    revenue_variance_pct: float
    
    # Métadonnées
    pipeline_run_id: Optional[int]


class ProductAnalyticsResponse(BaseModel):
    """Analytics détaillés pour un produit."""
    
    menu_item_id: int
    menu_item_name: str
    category: Optional[str]
    
    # Ventes totales (historique)
    total_sales_qty: int
    total_sales_revenue: float
    
    # Prévisions moyennes
    avg_predicted_qty: float
    avg_predicted_revenue: float
    avg_confidence: float
    
    # Performance
    forecast_accuracy_qty: float  # % précision quantité
    forecast_accuracy_revenue: float  # % précision CA
    
    # Segmentation client (top 5 clients pour ce produit)
    top_customers: List[dict]
    
    # Périodes à forte demande
    peak_days: List[str]
    peak_quantity: int


class CustomerAnalyticsResponse(BaseModel):
    """Analytics détaillés pour un client."""
    
    customer_id: int
    customer_name: str
    customer_email: Optional[str]
    
    # Comportement d'achat
    total_orders: int
    total_items_purchased: int
    total_spent: float
    avg_order_value: float
    
    # Produits préférés (top 5)
    favorite_products: List[dict]
    
    # Fréquence d'achat
    first_order_date: Optional[str]
    last_order_date: Optional[str]
    avg_days_between_orders: float
    
    # Prévisions personnalisées
    predicted_next_order_date: Optional[str]
    predicted_next_order_value: float


# ============================================================
# 🔍 Endpoints : Liste & Filtres
# ============================================================

@router.get("/", response_model=List[ForecastResponse])
async def get_forecasts(
    store_id: Optional[int] = Query(None, description="Filtrer par magasin"),
    menu_item_id: Optional[int] = Query(None, description="Filtrer par produit"),
    date_from: Optional[date] = Query(None, description="Date début (YYYY-MM-DD)"),
    date_to: Optional[date] = Query(None, description="Date fin (YYYY-MM-DD)"),
    pipeline_run_id: Optional[int] = Query(None, description="Filtrer par run du pipeline"),
    min_confidence: Optional[float] = Query(None, ge=0.0, le=1.0, description="Confiance minimale"),
    limit: int = Query(100, le=1000, description="Nombre max de résultats"),
    db: Session = Depends(get_db),
):
    """
    📋 Liste des prévisions avec filtres avancés.
    
    Permet de récupérer les prévisions selon plusieurs critères :
    - Par magasin/point de vente
    - Par produit
    - Par plage de dates
    - Par exécution du pipeline ML
    - Par niveau de confiance minimum
    """
    query = select(SalesForecast).options(
        selectinload(SalesForecast.store),
        selectinload(SalesForecast.menu_item),
        selectinload(SalesForecast.pipeline_run),
    )
    
    # Filtres
    filters = []
    if store_id:
        filters.append(SalesForecast.store_id == store_id)
    if menu_item_id:
        filters.append(SalesForecast.menu_item_id == menu_item_id)
    if date_from:
        filters.append(SalesForecast.date >= date_from)
    if date_to:
        filters.append(SalesForecast.date <= date_to)
    if pipeline_run_id:
        filters.append(SalesForecast.pipeline_run_id == pipeline_run_id)
    if min_confidence is not None:
        filters.append(SalesForecast.confidence >= min_confidence)
    
    if filters:
        query = query.where(and_(*filters))
    
    query = query.order_by(SalesForecast.date.desc()).limit(limit)
    
    result = db.execute(query)
    forecasts = result.scalars().all()
    
    return [ForecastResponse(**f.as_dict()) for f in forecasts]


@router.get("/vs-actual", response_model=List[ForecastVsActualResponse])
async def get_forecast_vs_actual(
    date_from: date = Query(..., description="Date début obligatoire"),
    date_to: Optional[date] = Query(None, description="Date fin (défaut: date_from)"),
    menu_item_id: Optional[int] = Query(None, description="Filtrer par produit"),
    store_id: Optional[int] = Query(None, description="Filtrer par magasin"),
    db: Session = Depends(get_db),
):
    """
    📊 Comparaison prévisions vs ventes réelles.
    
    Compare les prévisions ML avec :
    - Les ventes e-commerce réelles (CustomerOrderItem)
    - Les ventes internes (OrderItem)
    
    Calcule les écarts en quantité et CA.
    """
    if not date_to:
        date_to = date_from
    
    # 1️⃣ Récupérer les prévisions
    forecast_query = select(SalesForecast).options(
        selectinload(SalesForecast.store),
        selectinload(SalesForecast.menu_item),
    ).where(
        and_(
            SalesForecast.date >= date_from,
            SalesForecast.date <= date_to,
        )
    )
    
    if menu_item_id:
        forecast_query = forecast_query.where(SalesForecast.menu_item_id == menu_item_id)
    if store_id:
        forecast_query = forecast_query.where(SalesForecast.store_id == store_id)
    
    forecasts = db.execute(forecast_query).scalars().all()
    
    # 2️⃣ Récupérer les ventes réelles e-commerce
    ecommerce_query = select(
        CustomerOrderItem.menu_item_id,
        func.date(CustomerOrder.created_at).label("order_date"),
        func.sum(CustomerOrderItem.quantity).label("qty"),
        func.sum(CustomerOrderItem.total_price).label("revenue"),
    ).join(
        CustomerOrder, CustomerOrderItem.order_id == CustomerOrder.id
    ).where(
        and_(
            func.date(CustomerOrder.created_at) >= date_from,
            func.date(CustomerOrder.created_at) <= date_to,
            CustomerOrder.status.in_(["confirmed", "preparing", "ready", "delivered"]),
        )
    ).group_by(CustomerOrderItem.menu_item_id, func.date(CustomerOrder.created_at))
    
    if menu_item_id:
        ecommerce_query = ecommerce_query.where(CustomerOrderItem.menu_item_id == menu_item_id)
    
    ecommerce_sales = db.execute(ecommerce_query).all()
    ecommerce_dict = {(row.menu_item_id, row.order_date): row for row in ecommerce_sales}
    
    # 3️⃣ Récupérer les ventes internes
    internal_query = select(
        OrderItem.menu_item_id,
        func.date(Order.order_date).label("order_date"),
        func.sum(OrderItem.quantity).label("qty"),
        func.sum(OrderItem.total_price).label("revenue"),
    ).join(
        Order, OrderItem.order_id == Order.id
    ).where(
        and_(
            func.date(Order.order_date) >= date_from,
            func.date(Order.order_date) <= date_to,
            Order.status == "completed",
        )
    ).group_by(OrderItem.menu_item_id, func.date(Order.order_date))
    
    if menu_item_id:
        internal_query = internal_query.where(OrderItem.menu_item_id == menu_item_id)
    
    internal_sales = db.execute(internal_query).all()
    internal_dict = {(row.menu_item_id, row.order_date): row for row in internal_sales}
    
    # 4️⃣ Construire la réponse comparative
    results = []
    
    for forecast in forecasts:
        fdate = forecast.date
        item_id = forecast.menu_item_id
        
        # Ventes e-commerce
        ecom = ecommerce_dict.get((item_id, fdate))
        qty_ecom = int(ecom.qty) if ecom else 0
        rev_ecom = float(ecom.revenue) if ecom else 0.0
        
        # Ventes internes
        internal = internal_dict.get((item_id, fdate))
        qty_int = int(internal.qty) if internal else 0
        rev_int = float(internal.revenue) if internal else 0.0
        
        # Totaux
        qty_total = qty_ecom + qty_int
        rev_total = rev_ecom + rev_int
        
        # Écarts
        pred_qty = float(forecast.predicted_quantity or 0.0)
        pred_rev = float(forecast.predicted_revenue or 0.0)
        
        qty_var = qty_total - pred_qty
        qty_var_pct = (qty_var / pred_qty * 100) if pred_qty > 0 else 0.0
        
        rev_var = rev_total - pred_rev
        rev_var_pct = (rev_var / pred_rev * 100) if pred_rev > 0 else 0.0
        
        results.append(ForecastVsActualResponse(
            date=fdate.isoformat(),
            menu_item_id=item_id or 0,
            menu_item_name=forecast.menu_item.name if forecast.menu_item else "N/A",
            store_id=forecast.store_id,
            store_name=forecast.store.name if forecast.store else None,
            predicted_quantity=pred_qty,
            predicted_revenue=pred_rev,
            confidence=float(forecast.confidence or 0.0),
            actual_quantity_ecommerce=qty_ecom,
            actual_revenue_ecommerce=rev_ecom,
            actual_quantity_internal=qty_int,
            actual_revenue_internal=rev_int,
            actual_quantity_total=qty_total,
            actual_revenue_total=rev_total,
            quantity_variance=round(qty_var, 2),
            quantity_variance_pct=round(qty_var_pct, 2),
            revenue_variance=round(rev_var, 2),
            revenue_variance_pct=round(rev_var_pct, 2),
            pipeline_run_id=forecast.pipeline_run_id,
        ))
    
    return results


# ============================================================
# 🎯 Analytics Produit
# ============================================================

@router.get("/analytics/product/{menu_item_id}", response_model=ProductAnalyticsResponse)
async def get_product_analytics(
    menu_item_id: int,
    days_back: int = Query(30, ge=1, le=365, description="Nombre de jours d'historique"),
    db: Session = Depends(get_db),
):
    """
    🎯 Analytics détaillés pour un produit spécifique.
    
    Fournit :
    - Ventes totales (e-commerce + interne)
    - Prévisions moyennes et précision
    - Top 5 clients pour ce produit
    - Périodes à forte demande
    """
    # Vérifier que le produit existe
    menu_item = db.execute(
        select(MenuItem).where(MenuItem.id == menu_item_id)
    ).scalar_one_or_none()
    
    if not menu_item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Produit {menu_item_id} introuvable"
        )
    
    date_cutoff = datetime.now().date() - timedelta(days=days_back)
    
    # Ventes e-commerce
    ecom_stats = db.execute(
        select(
            func.sum(CustomerOrderItem.quantity).label("qty"),
            func.sum(CustomerOrderItem.total_price).label("revenue"),
        ).join(
            CustomerOrder, CustomerOrderItem.order_id == CustomerOrder.id
        ).where(
            and_(
                CustomerOrderItem.menu_item_id == menu_item_id,
                func.date(CustomerOrder.created_at) >= date_cutoff,
                CustomerOrder.status.in_(["confirmed", "preparing", "ready", "delivered"]),
            )
        )
    ).one_or_none()
    
    qty_ecom = int(ecom_stats.qty or 0)
    rev_ecom = float(ecom_stats.revenue or 0.0)
    
    # Ventes internes
    int_stats = db.execute(
        select(
            func.sum(OrderItem.quantity).label("qty"),
            func.sum(OrderItem.total_price).label("revenue"),
        ).join(
            Order, OrderItem.order_id == Order.id
        ).where(
            and_(
                OrderItem.menu_item_id == menu_item_id,
                func.date(Order.order_date) >= date_cutoff,
                Order.status == "completed",
            )
        )
    ).one_or_none()
    
    qty_int = int(int_stats.qty or 0)
    rev_int = float(int_stats.revenue or 0.0)
    
    total_qty = qty_ecom + qty_int
    total_rev = rev_ecom + rev_int
    
    # Prévisions moyennes
    forecast_stats = db.execute(
        select(
            func.avg(SalesForecast.predicted_quantity).label("avg_qty"),
            func.avg(SalesForecast.predicted_revenue).label("avg_rev"),
            func.avg(SalesForecast.confidence).label("avg_conf"),
        ).where(
            and_(
                SalesForecast.menu_item_id == menu_item_id,
                SalesForecast.date >= date_cutoff,
            )
        )
    ).one_or_none()
    
    avg_pred_qty = float(forecast_stats.avg_qty or 0.0)
    avg_pred_rev = float(forecast_stats.avg_rev or 0.0)
    avg_conf = float(forecast_stats.avg_conf or 0.0)
    
    # Précision des prévisions (simplifiée)
    accuracy_qty = 100.0 - abs((total_qty - avg_pred_qty) / total_qty * 100) if total_qty > 0 else 0.0
    accuracy_rev = 100.0 - abs((total_rev - avg_pred_rev) / total_rev * 100) if total_rev > 0 else 0.0
    
    # Top 5 clients
    top_customers_raw = db.execute(
        select(
            Customer.id,
            Customer.name,
            func.sum(CustomerOrderItem.quantity).label("qty"),
            func.sum(CustomerOrderItem.total_price).label("spent"),
        ).join(
            CustomerOrder, CustomerOrderItem.order_id == CustomerOrder.id
        ).join(
            Customer, CustomerOrder.customer_id == Customer.id
        ).where(
            and_(
                CustomerOrderItem.menu_item_id == menu_item_id,
                func.date(CustomerOrder.created_at) >= date_cutoff,
            )
        ).group_by(Customer.id, Customer.name)
        .order_by(func.sum(CustomerOrderItem.quantity).desc())
        .limit(5)
    ).all()
    
    top_customers = [
        {
            "customer_id": row.id,
            "customer_name": row.name,
            "quantity_purchased": int(row.qty),
            "total_spent": float(row.spent),
        }
        for row in top_customers_raw
    ]
    
    # Jours à forte demande (top 3)
    peak_days_raw = db.execute(
        select(
            func.date(CustomerOrder.created_at).label("day"),
            func.sum(CustomerOrderItem.quantity).label("qty"),
        ).join(
            CustomerOrder, CustomerOrderItem.order_id == CustomerOrder.id
        ).where(
            and_(
                CustomerOrderItem.menu_item_id == menu_item_id,
                func.date(CustomerOrder.created_at) >= date_cutoff,
            )
        ).group_by(func.date(CustomerOrder.created_at))
        .order_by(func.sum(CustomerOrderItem.quantity).desc())
        .limit(3)
    ).all()
    
    peak_days = [row.day.isoformat() for row in peak_days_raw]
    peak_qty = int(peak_days_raw[0].qty) if peak_days_raw else 0
    
    return ProductAnalyticsResponse(
        menu_item_id=menu_item_id,
        menu_item_name=menu_item.name,
        category=menu_item.category,
        total_sales_qty=total_qty,
        total_sales_revenue=round(total_rev, 2),
        avg_predicted_qty=round(avg_pred_qty, 2),
        avg_predicted_revenue=round(avg_pred_rev, 2),
        avg_confidence=round(avg_conf, 3),
        forecast_accuracy_qty=round(max(0, accuracy_qty), 2),
        forecast_accuracy_revenue=round(max(0, accuracy_rev), 2),
        top_customers=top_customers,
        peak_days=peak_days,
        peak_quantity=peak_qty,
    )


# ============================================================
# 👤 Analytics Client
# ============================================================

@router.get("/analytics/customer/{customer_id}", response_model=CustomerAnalyticsResponse)
async def get_customer_analytics(
    customer_id: int,
    db: Session = Depends(get_db),
):
    """
    👤 Analytics détaillés pour un client spécifique.
    
    Fournit :
    - Historique d'achats (e-commerce uniquement)
    - Produits préférés (top 5)
    - Fréquence d'achat
    - Prévisions personnalisées de prochaine commande
    """
    # Vérifier que le client existe
    customer = db.execute(
        select(Customer).where(Customer.id == customer_id)
    ).scalar_one_or_none()
    
    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Client {customer_id} introuvable"
        )
    
    # Stats globales
    order_stats = db.execute(
        select(
            func.count(func.distinct(CustomerOrder.id)).label("nb_orders"),
            func.sum(CustomerOrderItem.quantity).label("nb_items"),
            func.sum(CustomerOrder.total_amount).label("total_spent"),
            func.min(CustomerOrder.created_at).label("first_order"),
            func.max(CustomerOrder.created_at).label("last_order"),
        ).join(
            CustomerOrderItem, CustomerOrder.id == CustomerOrderItem.order_id
        ).where(
            and_(
                CustomerOrder.customer_id == customer_id,
                CustomerOrder.status.in_(["confirmed", "preparing", "ready", "delivered"]),
            )
        )
    ).one_or_none()
    
    nb_orders = int(order_stats.nb_orders or 0)
    nb_items = int(order_stats.nb_items or 0)
    total_spent = float(order_stats.total_spent or 0.0)
    avg_order_value = round(total_spent / nb_orders, 2) if nb_orders > 0 else 0.0
    
    first_order_date = order_stats.first_order.isoformat() if order_stats.first_order else None
    last_order_date = order_stats.last_order.isoformat() if order_stats.last_order else None
    
    # Fréquence d'achat
    if order_stats.first_order and order_stats.last_order and nb_orders > 1:
        days_span = (order_stats.last_order - order_stats.first_order).days
        avg_days_between = round(days_span / (nb_orders - 1), 1)
    else:
        avg_days_between = 0.0
    
    # Produits préférés (top 5)
    fav_products_raw = db.execute(
        select(
            MenuItem.id,
            MenuItem.name,
            func.sum(CustomerOrderItem.quantity).label("qty"),
            func.sum(CustomerOrderItem.total_price).label("spent"),
        ).join(
            MenuItem, CustomerOrderItem.menu_item_id == MenuItem.id
        ).join(
            CustomerOrder, CustomerOrderItem.order_id == CustomerOrder.id
        ).where(
            CustomerOrder.customer_id == customer_id
        ).group_by(MenuItem.id, MenuItem.name)
        .order_by(func.sum(CustomerOrderItem.quantity).desc())
        .limit(5)
    ).all()
    
    fav_products = [
        {
            "menu_item_id": row.id,
            "menu_item_name": row.name,
            "quantity_purchased": int(row.qty),
            "total_spent": float(row.spent),
        }
        for row in fav_products_raw
    ]
    
    # Prévision simple de prochaine commande
    if avg_days_between > 0 and order_stats.last_order:
        predicted_next = order_stats.last_order + timedelta(days=int(avg_days_between))
        predicted_next_str = predicted_next.date().isoformat()
    else:
        predicted_next_str = None
    
    predicted_value = avg_order_value  # Simple : on prend la moyenne
    
    return CustomerAnalyticsResponse(
        customer_id=customer_id,
        customer_name=customer.name or f"{customer.first_name} {customer.last_name}",
        customer_email=customer.email,
        total_orders=nb_orders,
        total_items_purchased=nb_items,
        total_spent=round(total_spent, 2),
        avg_order_value=avg_order_value,
        favorite_products=fav_products,
        first_order_date=first_order_date,
        last_order_date=last_order_date,
        avg_days_between_orders=avg_days_between,
        predicted_next_order_date=predicted_next_str,
        predicted_next_order_value=predicted_value,
    )


# ============================================================
# 🔧 Endpoints : Pipeline & Métadonnées
# ============================================================

@router.get("/pipeline-runs", response_model=List[dict])
async def get_pipeline_runs(
    limit: int = Query(10, le=100, description="Nombre max de runs à retourner"),
    db: Session = Depends(get_db),
):
    """
    🔧 Liste des exécutions récentes du pipeline ML.
    
    Retourne l'historique des runs avec leurs statistiques.
    """
    query = select(PipelineRun).order_by(PipelineRun.created_at.desc()).limit(limit)
    runs = db.execute(query).scalars().all()
    
    return [run.as_dict() for run in runs]


@router.get("/pipeline-runs/{run_id}/forecasts", response_model=List[ForecastResponse])
async def get_forecasts_by_pipeline_run(
    run_id: int,
    db: Session = Depends(get_db),
):
    """
    🔧 Récupère toutes les prévisions générées par un run spécifique du pipeline.
    """
    # Vérifier que le run existe
    run = db.execute(
        select(PipelineRun).where(PipelineRun.id == run_id)
    ).scalar_one_or_none()
    
    if not run:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Pipeline run {run_id} introuvable"
        )
    
    query = select(SalesForecast).options(
        selectinload(SalesForecast.store),
        selectinload(SalesForecast.menu_item),
    ).where(SalesForecast.pipeline_run_id == run_id)
    
    forecasts = db.execute(query).scalars().all()
    
    return [ForecastResponse(**f.as_dict()) for f in forecasts]
