#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📊 API Endpoints : /api/customer-orders (Délice'Go v11.0 ✅)
------------------------------------------------------------
Expose les vues SQL d'analyse des commandes clients e-commerce.

Endpoints :
 - GET /summary → Synthèse globale
 - GET /by-store → Répartition par magasin
 - GET /by-item → Répartition par produit
 - GET /dashboard → Vue consolidée (totaux + best)

Basé sur les vues SQL :
 - view_customer_orders_summary
 - view_customer_orders_by_store
 - view_customer_orders_by_item
 - view_customer_orders_dashboard
============================================================
"""

from __future__ import annotations
from typing import List, Optional
from datetime import datetime

from fastapi import APIRouter, Depends, Query, HTTPException, status
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field

from backend.db import get_db  # Adapter selon votre setup
from backend.models.views.customer_orders_views import (
    ViewCustomerOrdersSummary,
    ViewCustomerOrdersByStore,
    ViewCustomerOrdersByItem,
    ViewCustomerOrdersDashboard,
)

# ============================================================
# 🔧 Configuration du Router
# ============================================================

router = APIRouter(
    prefix="/api/customer-orders",
    tags=["Customer Orders Analytics"],
)


# ============================================================
# 📊 Schémas Pydantic (Response Models)
# ============================================================

class SummaryResponse(BaseModel):
    """Synthèse globale des commandes clients."""
    
    total_orders: int
    total_customers: int
    total_revenue: float
    avg_order_value: float
    first_order_date: Optional[str]
    last_order_date: Optional[str]

    class Config:
        from_attributes = True


class ByStoreResponse(BaseModel):
    """Statistiques par point de vente."""
    
    store_id: int
    store_name: Optional[str]
    total_orders: int
    unique_customers: int
    total_revenue: float
    avg_order_value: float
    first_order_date: Optional[str]
    last_order_date: Optional[str]

    class Config:
        from_attributes = True


class ByItemResponse(BaseModel):
    """Statistiques par produit."""
    
    menu_item_id: int
    menu_item_name: Optional[str]
    category: Optional[str]
    total_qty_sold: int
    total_revenue: float
    total_orders: int
    unique_customers: int
    last_order_date: Optional[str]

    class Config:
        from_attributes = True


class DashboardResponse(BaseModel):
    """Vue consolidée du dashboard."""
    
    # Totaux globaux
    total_orders_global: int
    total_customers_global: int
    total_revenue_global: float
    avg_order_value_global: float
    first_order_date: Optional[str]
    last_order_date: Optional[str]
    
    # Meilleur magasin
    best_store_id: Optional[int]
    best_store_name: Optional[str]
    best_store_revenue: Optional[float]
    best_store_orders: Optional[int]
    best_store_aov: Optional[float]
    
    # Meilleur produit
    best_item_id: Optional[int]
    best_item_name: Optional[str]
    best_item_category: Optional[str]
    best_item_revenue: Optional[float]
    best_item_qty: Optional[int]
    best_item_orders: Optional[int]

    class Config:
        from_attributes = True


# ============================================================
# 📋 Endpoints
# ============================================================

@router.get("/summary", response_model=SummaryResponse)
async def get_customer_orders_summary(
    db: Session = Depends(get_db),
):
    """
    📊 **Synthèse globale des commandes clients e-commerce.**
    
    Retourne :
    - Nombre total de commandes
    - Nombre de clients uniques
    - Chiffre d'affaires total
    - Panier moyen
    - Dates extrêmes (première/dernière commande)
    
    **Exclut** : Commandes annulées ou en brouillon
    """
    result = db.execute(select(ViewCustomerOrdersSummary)).scalar_one_or_none()
    
    if not result:
        # Retourner des valeurs par défaut si aucune donnée
        return SummaryResponse(
            total_orders=0,
            total_customers=0,
            total_revenue=0.0,
            avg_order_value=0.0,
            first_order_date=None,
            last_order_date=None,
        )
    
    return SummaryResponse(
        total_orders=result.total_orders or 0,
        total_customers=result.total_customers or 0,
        total_revenue=round(result.total_revenue or 0.0, 2),
        avg_order_value=round(result.avg_order_value or 0.0, 2),
        first_order_date=result.first_order_date.isoformat() if result.first_order_date else None,
        last_order_date=result.last_order_date.isoformat() if result.last_order_date else None,
    )


@router.get("/by-store", response_model=List[ByStoreResponse])
async def get_customer_orders_by_store(
    limit: int = Query(50, le=500, description="Nombre max de magasins"),
    min_revenue: Optional[float] = Query(None, ge=0, description="CA minimum (€)"),
    db: Session = Depends(get_db),
):
    """
    🏪 **Répartition des commandes par point de vente.**
    
    Agrège par magasin :
    - Volume de commandes
    - Clients distincts
    - Chiffre d'affaires total
    - Panier moyen
    - Dates extrêmes
    
    **Tri** : Par CA décroissant
    """
    query = select(ViewCustomerOrdersByStore)
    
    if min_revenue is not None:
        query = query.where(ViewCustomerOrdersByStore.total_revenue >= min_revenue)
    
    query = query.limit(limit)
    
    results = db.execute(query).scalars().all()
    
    return [
        ByStoreResponse(
            store_id=r.store_id,
            store_name=r.store_name,
            total_orders=r.total_orders or 0,
            unique_customers=r.unique_customers or 0,
            total_revenue=round(r.total_revenue or 0.0, 2),
            avg_order_value=round(r.avg_order_value or 0.0, 2),
            first_order_date=r.first_order_date.isoformat() if r.first_order_date else None,
            last_order_date=r.last_order_date.isoformat() if r.last_order_date else None,
        )
        for r in results
    ]


@router.get("/by-item", response_model=List[ByItemResponse])
async def get_customer_orders_by_item(
    limit: int = Query(50, le=500, description="Nombre max de produits"),
    category: Optional[str] = Query(None, description="Filtrer par catégorie"),
    min_qty: Optional[int] = Query(None, ge=0, description="Quantité minimum vendue"),
    db: Session = Depends(get_db),
):
    """
    🍽️ **Répartition des commandes par produit.**
    
    Agrège par produit :
    - Quantité totale vendue
    - Chiffre d'affaires total
    - Nombre de commandes
    - Nombre de clients uniques
    - Dernière date de commande
    
    **Tri** : Par CA décroissant
    """
    query = select(ViewCustomerOrdersByItem)
    
    # Filtres
    if category:
        query = query.where(ViewCustomerOrdersByItem.category == category)
    
    if min_qty is not None:
        query = query.where(ViewCustomerOrdersByItem.total_qty_sold >= min_qty)
    
    query = query.limit(limit)
    
    results = db.execute(query).scalars().all()
    
    return [
        ByItemResponse(
            menu_item_id=r.menu_item_id,
            menu_item_name=r.menu_item_name,
            category=r.category,
            total_qty_sold=r.total_qty_sold or 0,
            total_revenue=round(r.total_revenue or 0.0, 2),
            total_orders=r.total_orders or 0,
            unique_customers=r.unique_customers or 0,
            last_order_date=r.last_order_date.isoformat() if r.last_order_date else None,
        )
        for r in results
    ]


@router.get("/dashboard", response_model=DashboardResponse)
async def get_customer_orders_dashboard(
    db: Session = Depends(get_db),
):
    """
    🎯 **Vue consolidée du dashboard Customer Orders.**
    
    Combine en une seule requête :
    - **Totaux globaux** (commandes, clients, CA, panier moyen)
    - **Meilleur magasin** (par CA)
    - **Meilleur produit** (par CA)
    
    Idéal pour afficher un dashboard récapitulatif en une seule requête.
    """
    result = db.execute(select(ViewCustomerOrdersDashboard)).scalar_one_or_none()
    
    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Aucune donnée disponible pour le dashboard"
        )
    
    return DashboardResponse(
        # Totaux
        total_orders_global=result.total_orders_global or 0,
        total_customers_global=result.total_customers_global or 0,
        total_revenue_global=round(result.total_revenue_global or 0.0, 2),
        avg_order_value_global=round(result.avg_order_value_global or 0.0, 2),
        first_order_date=result.first_order_date.isoformat() if result.first_order_date else None,
        last_order_date=result.last_order_date.isoformat() if result.last_order_date else None,
        
        # Best store
        best_store_id=result.best_store_id,
        best_store_name=result.best_store_name,
        best_store_revenue=round(result.best_store_revenue or 0.0, 2) if result.best_store_revenue else None,
        best_store_orders=result.best_store_orders,
        best_store_aov=round(result.best_store_aov or 0.0, 2) if result.best_store_aov else None,
        
        # Best item
        best_item_id=result.best_item_id,
        best_item_name=result.best_item_name,
        best_item_category=result.best_item_category,
        best_item_revenue=round(result.best_item_revenue or 0.0, 2) if result.best_item_revenue else None,
        best_item_qty=result.best_item_qty,
        best_item_orders=result.best_item_orders,
    )


# ============================================================
# 📊 Endpoints complémentaires
# ============================================================

@router.get("/top-stores", response_model=List[ByStoreResponse])
async def get_top_stores(
    limit: int = Query(10, le=50, description="Top N magasins"),
    db: Session = Depends(get_db),
):
    """
    🏆 **Top N magasins par chiffre d'affaires.**
    
    Retourne les magasins les plus performants en termes de CA.
    """
    query = select(ViewCustomerOrdersByStore).limit(limit)
    results = db.execute(query).scalars().all()
    
    return [
        ByStoreResponse(
            store_id=r.store_id,
            store_name=r.store_name,
            total_orders=r.total_orders or 0,
            unique_customers=r.unique_customers or 0,
            total_revenue=round(r.total_revenue or 0.0, 2),
            avg_order_value=round(r.avg_order_value or 0.0, 2),
            first_order_date=r.first_order_date.isoformat() if r.first_order_date else None,
            last_order_date=r.last_order_date.isoformat() if r.last_order_date else None,
        )
        for r in results
    ]


@router.get("/top-items", response_model=List[ByItemResponse])
async def get_top_items(
    limit: int = Query(10, le=100, description="Top N produits"),
    db: Session = Depends(get_db),
):
    """
    🏆 **Top N produits par chiffre d'affaires.**
    
    Retourne les produits best-sellers en termes de CA.
    """
    query = select(ViewCustomerOrdersByItem).limit(limit)
    results = db.execute(query).scalars().all()
    
    return [
        ByItemResponse(
            menu_item_id=r.menu_item_id,
            menu_item_name=r.menu_item_name,
            category=r.category,
            total_qty_sold=r.total_qty_sold or 0,
            total_revenue=round(r.total_revenue or 0.0, 2),
            total_orders=r.total_orders or 0,
            unique_customers=r.unique_customers or 0,
            last_order_date=r.last_order_date.isoformat() if r.last_order_date else None,
        )
        for r in results
    ]


# ============================================================
# 🔍 Endpoint de validation
# ============================================================

@router.get("/health")
async def health_check(db: Session = Depends(get_db)):
    """
    ✅ **Health check des vues SQL.**
    
    Vérifie que toutes les vues sont accessibles.
    """
    try:
        # Test chaque vue
        summary = db.execute(select(ViewCustomerOrdersSummary)).scalar_one_or_none()
        by_store = db.execute(select(ViewCustomerOrdersByStore).limit(1)).scalar_one_or_none()
        by_item = db.execute(select(ViewCustomerOrdersByItem).limit(1)).scalar_one_or_none()
        dashboard = db.execute(select(ViewCustomerOrdersDashboard)).scalar_one_or_none()
        
        return {
            "status": "healthy",
            "views": {
                "view_customer_orders_summary": "✅" if summary is not None else "⚠️ vide",
                "view_customer_orders_by_store": "✅" if by_store is not None else "⚠️ vide",
                "view_customer_orders_by_item": "✅" if by_item is not None else "⚠️ vide",
                "view_customer_orders_dashboard": "✅" if dashboard is not None else "⚠️ vide",
            },
            "message": "Toutes les vues sont accessibles"
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors du health check : {str(e)}"
        )
