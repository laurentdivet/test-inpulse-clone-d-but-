#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📊 API Internal - Dashboard Fournisseurs Avancé (Phase 3)
------------------------------------------------------------
Analyses avancées des fournisseurs :
 - Délais de livraison moyens
 - Taux de conformité réception
 - Écarts de prix
 - Ranking fournisseurs
 - Historique performance
============================================================
"""

import logging
from datetime import datetime, timedelta
from typing import Dict, List
from decimal import Decimal
from statistics import mean, stdev

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func, and_, desc, case
from sqlalchemy.orm import Session

from backend.db import get_db
from backend.models.supplier import Supplier
from backend.models.supplier_order import SupplierOrder
from backend.models.reception_detail import ReceptionDetail
from backend.models.purchase import Purchase

logger = logging.getLogger("api.internal.suppliers_dashboard")

router = APIRouter(
    prefix="/api/internal/suppliers",
    tags=["Suppliers Dashboard"]
)


# ============================================================
# 1. ENDPOINT : Performance globale fournisseur
# ============================================================

@router.get(
    "/{supplier_id}/performance",
    summary="📊 Performance fournisseur",
    description="Analyse complète de la performance d'un fournisseur"
)
def get_supplier_performance(
    supplier_id: int,
    days: int = Query(90, description="Période d'analyse (jours)"),
    db: Session = Depends(get_db)
):
    """
    Analyse complète performance fournisseur.
    
    Métriques :
    - Nombre de commandes
    - Montant total acheté
    - Délai moyen de livraison
    - Taux de conformité
    - Écart prix moyen
    - Score global
    """
    
    logger.info(f"📊 Performance fournisseur {supplier_id} sur {days} jours")
    
    supplier = db.get(Supplier, supplier_id)
    if not supplier:
        raise HTTPException(status_code=404, detail="Fournisseur non trouvé")
    
    start_date = datetime.now() - timedelta(days=days)
    
    # Récupérer commandes
    orders = db.scalars(
        select(SupplierOrder).where(
            and_(
                SupplierOrder.supplier_id == supplier_id,
                SupplierOrder.created_at >= start_date
            )
        )
    ).all()
    
    if not orders:
        return {
            "supplier_id": supplier_id,
            "supplier_name": supplier.name,
            "period_days": days,
            "no_data": True,
            "message": "Aucune commande sur la période"
        }
    
    # Métriques
    total_orders = len(orders)
    total_amount = sum(float(o.total_cost) for o in orders)
    
    # Commandes réceptionnées
    received_orders = [o for o in orders if o.status == "RECEIVED"]
    
    # Délai moyen livraison (CONFIRMED → RECEIVED)
    delivery_times = []
    for order in received_orders:
        if order.confirmed_at and order.received_at:
            delta = (order.received_at - order.confirmed_at).days
            delivery_times.append(delta)
    
    avg_delivery_days = mean(delivery_times) if delivery_times else None
    
    # Taux de conformité (réceptions sans écarts problématiques)
    conformity_rate = None
    if received_orders:
        reception_details = db.scalars(
            select(ReceptionDetail).where(
                ReceptionDetail.supplier_order_id.in_([o.id for o in received_orders])
            )
        ).all()
        
        if reception_details:
            problematic_count = sum(1 for rd in reception_details if rd.is_problematic())
            conformity_rate = ((len(reception_details) - problematic_count) / len(reception_details)) * 100
    
    # Écart prix moyen
    price_variances = []
    if received_orders:
        reception_details = db.scalars(
            select(ReceptionDetail).where(
                ReceptionDetail.supplier_order_id.in_([o.id for o in received_orders])
            )
        ).all()
        
        for rd in reception_details:
            if rd.price_variance:
                price_variances.append(float(rd.price_variance))
    
    avg_price_variance = mean(price_variances) if price_variances else 0.0
    
    # Score global (0-100)
    # - Conformité : 40%
    # - Délai : 30%
    # - Prix : 30%
    score_components = []
    
    if conformity_rate is not None:
        score_components.append(conformity_rate * 0.4)
    
    if avg_delivery_days is not None:
        # Score délai : 100 si <= 3j, 50 si 7j, 0 si >= 14j
        delivery_score = max(0, min(100, 100 - (avg_delivery_days - 3) * 10))
        score_components.append(delivery_score * 0.3)
    
    # Score prix : 100 si pas d'écart, pénalité si écart > 5%
    if price_variances:
        avg_variance_percent = (avg_price_variance / 10) * 100 if avg_price_variance else 0
        price_score = max(0, 100 - abs(avg_variance_percent) * 20)
        score_components.append(price_score * 0.3)
    
    global_score = sum(score_components) if score_components else None
    
    logger.info(f"   ✅ Performance calculée : score={global_score:.1f if global_score else 'N/A'}")
    
    return {
        "supplier_id": supplier_id,
        "supplier_name": supplier.name,
        "period": {
            "start_date": start_date.isoformat(),
            "end_date": datetime.now().isoformat(),
            "days": days
        },
        "orders": {
            "total": total_orders,
            "received": len(received_orders),
            "pending": total_orders - len(received_orders)
        },
        "financial": {
            "total_amount": round(total_amount, 2),
            "avg_order_amount": round(total_amount / total_orders, 2) if total_orders > 0 else 0
        },
        "delivery": {
            "avg_days": round(avg_delivery_days, 1) if avg_delivery_days else None,
            "min_days": min(delivery_times) if delivery_times else None,
            "max_days": max(delivery_times) if delivery_times else None
        },
        "quality": {
            "conformity_rate": round(conformity_rate, 1) if conformity_rate else None,
            "avg_price_variance": round(avg_price_variance, 2),
            "price_variance_percent": round((avg_price_variance / 10) * 100, 2) if avg_price_variance else 0
        },
        "score": {
            "global_score": round(global_score, 1) if global_score else None,
            "rating": (
                "Excellent" if global_score and global_score >= 90 else
                "Bon" if global_score and global_score >= 75 else
                "Moyen" if global_score and global_score >= 60 else
                "Faible" if global_score else None
            )
        }
    }


# ============================================================
# 2. ENDPOINT : Ranking fournisseurs
# ============================================================

@router.get(
    "/ranking",
    summary="🏆 Classement fournisseurs",
    description="Classement des fournisseurs par performance"
)
def get_suppliers_ranking(
    days: int = Query(90, description="Période d'analyse"),
    metric: str = Query("score", description="Métrique de tri (score, conformity, delivery, price)"),
    limit: int = Query(10, description="Nombre de résultats"),
    db: Session = Depends(get_db)
):
    """
    Classement des fournisseurs par performance.
    
    Métriques disponibles :
    - score : Score global
    - conformity : Taux de conformité
    - delivery : Délai de livraison
    - price : Écart de prix
    """
    
    logger.info(f"🏆 Ranking fournisseurs (metric={metric}, days={days})")
    
    suppliers = db.scalars(select(Supplier)).all()
    
    rankings = []
    
    for supplier in suppliers:
        # Récupérer performance
        perf_data = get_supplier_performance(supplier.id, days, db)
        
        if perf_data.get("no_data"):
            continue
        
        rankings.append({
            "supplier_id": supplier.id,
            "supplier_name": supplier.name,
            "global_score": perf_data["score"]["global_score"],
            "conformity_rate": perf_data["quality"]["conformity_rate"],
            "avg_delivery_days": perf_data["delivery"]["avg_days"],
            "avg_price_variance": perf_data["quality"]["avg_price_variance"],
            "total_orders": perf_data["orders"]["total"],
            "total_amount": perf_data["financial"]["total_amount"]
        })
    
    # Tri selon métrique
    if metric == "score":
        rankings.sort(key=lambda x: x["global_score"] or 0, reverse=True)
    elif metric == "conformity":
        rankings.sort(key=lambda x: x["conformity_rate"] or 0, reverse=True)
    elif metric == "delivery":
        rankings.sort(key=lambda x: x["avg_delivery_days"] or 999, reverse=False)
    elif metric == "price":
        rankings.sort(key=lambda x: abs(x["avg_price_variance"] or 999), reverse=False)
    
    # Limiter résultats
    rankings = rankings[:limit]
    
    logger.info(f"   ✅ {len(rankings)} fournisseurs classés")
    
    return {
        "period_days": days,
        "metric": metric,
        "total_suppliers": len(rankings),
        "rankings": rankings
    }


# ============================================================
# 3. ENDPOINT : Historique performance
# ============================================================

@router.get(
    "/{supplier_id}/performance-history",
    summary="📈 Historique performance",
    description="Évolution mensuelle de la performance"
)
def get_supplier_performance_history(
    supplier_id: int,
    months: int = Query(12, description="Nombre de mois"),
    db: Session = Depends(get_db)
):
    """
    Historique mensuel de la performance fournisseur.
    """
    
    logger.info(f"📈 Historique performance fournisseur {supplier_id} sur {months} mois")
    
    supplier = db.get(Supplier, supplier_id)
    if not supplier:
        raise HTTPException(status_code=404, detail="Fournisseur non trouvé")
    
    history = []
    
    for i in range(months - 1, -1, -1):
        month_start = datetime.now() - timedelta(days=30 * (i + 1))
        month_end = datetime.now() - timedelta(days=30 * i)
        
        # Commandes du mois
        orders = db.scalars(
            select(SupplierOrder).where(
                and_(
                    SupplierOrder.supplier_id == supplier_id,
                    SupplierOrder.created_at >= month_start,
                    SupplierOrder.created_at < month_end
                )
            )
        ).all()
        
        if not orders:
            continue
        
        # Calculer métriques du mois
        total_orders = len(orders)
        total_amount = sum(float(o.total_cost) for o in orders)
        received_orders = [o for o in orders if o.status == "RECEIVED"]
        
        # Délai moyen
        delivery_times = []
        for order in received_orders:
            if order.confirmed_at and order.received_at:
                delta = (order.received_at - order.confirmed_at).days
                delivery_times.append(delta)
        
        avg_delivery = mean(delivery_times) if delivery_times else None
        
        # Conformité
        conformity = None
        if received_orders:
            reception_details = db.scalars(
                select(ReceptionDetail).where(
                    ReceptionDetail.supplier_order_id.in_([o.id for o in received_orders])
                )
            ).all()
            
            if reception_details:
                problematic = sum(1 for rd in reception_details if rd.is_problematic())
                conformity = ((len(reception_details) - problematic) / len(reception_details)) * 100
        
        history.append({
            "month": month_start.strftime("%Y-%m"),
            "orders_count": total_orders,
            "total_amount": round(total_amount, 2),
            "avg_delivery_days": round(avg_delivery, 1) if avg_delivery else None,
            "conformity_rate": round(conformity, 1) if conformity else None
        })
    
    logger.info(f"   ✅ {len(history)} mois d'historique")
    
    return {
        "supplier_id": supplier_id,
        "supplier_name": supplier.name,
        "months": months,
        "history": history
    }


# ============================================================
# 4. ENDPOINT : Analyse écarts prix
# ============================================================

@router.get(
    "/{supplier_id}/price-analysis",
    summary="💰 Analyse écarts prix",
    description="Analyse détaillée des écarts de prix"
)
def get_supplier_price_analysis(
    supplier_id: int,
    days: int = Query(90, description="Période d'analyse"),
    db: Session = Depends(get_db)
):
    """
    Analyse détaillée des écarts de prix facturés vs commandés.
    """
    
    logger.info(f"💰 Analyse prix fournisseur {supplier_id}")
    
    supplier = db.get(Supplier, supplier_id)
    if not supplier:
        raise HTTPException(status_code=404, detail="Fournisseur non trouvé")
    
    start_date = datetime.now() - timedelta(days=days)
    
    # Récupérer réceptions
    orders = db.scalars(
        select(SupplierOrder).where(
            and_(
                SupplierOrder.supplier_id == supplier_id,
                SupplierOrder.status == "RECEIVED",
                SupplierOrder.created_at >= start_date
            )
        )
    ).all()
    
    if not orders:
        return {
            "supplier_id": supplier_id,
            "no_data": True
        }
    
    # Récupérer détails réceptions
    reception_details = db.scalars(
        select(ReceptionDetail).where(
            ReceptionDetail.supplier_order_id.in_([o.id for o in orders])
        )
    ).all()
    
    # Analyser écarts
    price_variances = []
    total_ordered_amount = 0
    total_invoiced_amount = 0
    
    for rd in reception_details:
        ordered_amount = float(rd.quantity_ordered) * float(rd.unit_price_ordered)
        invoiced_amount = float(rd.quantity_received) * float(rd.unit_price_invoiced)
        
        total_ordered_amount += ordered_amount
        total_invoiced_amount += invoiced_amount
        
        if rd.price_variance:
            price_variances.append({
                "ingredient_id": rd.ingredient_id,
                "ingredient_name": rd.ingredient.name if rd.ingredient else None,
                "price_ordered": float(rd.unit_price_ordered),
                "price_invoiced": float(rd.unit_price_invoiced),
                "variance": float(rd.price_variance),
                "variance_percent": (float(rd.price_variance) / float(rd.unit_price_ordered) * 100) 
                                   if rd.unit_price_ordered > 0 else 0,
                "order_id": rd.supplier_order_id
            })
    
    # Stats
    total_variance = total_invoiced_amount - total_ordered_amount
    variance_percent = (total_variance / total_ordered_amount * 100) if total_ordered_amount > 0 else 0
    
    # Produits avec plus gros écarts
    top_variances = sorted(price_variances, key=lambda x: abs(x["variance_percent"]), reverse=True)[:10]
    
    logger.info(f"   ✅ Analyse : {len(price_variances)} écarts, variance totale={total_variance:.2f}€")
    
    return {
        "supplier_id": supplier_id,
        "supplier_name": supplier.name,
        "period_days": days,
        "summary": {
            "total_ordered_amount": round(total_ordered_amount, 2),
            "total_invoiced_amount": round(total_invoiced_amount, 2),
            "total_variance": round(total_variance, 2),
            "variance_percent": round(variance_percent, 2),
            "items_analyzed": len(reception_details)
        },
        "top_variances": top_variances[:10]
    }


# ============================================================
# 5. ENDPOINT : Comparaison fournisseurs
# ============================================================

@router.get(
    "/compare",
    summary="⚖️ Comparer fournisseurs",
    description="Comparaison côte à côte de plusieurs fournisseurs"
)
def compare_suppliers(
    supplier_ids: str = Query(..., description="IDs fournisseurs séparés par virgule"),
    days: int = Query(90, description="Période d'analyse"),
    db: Session = Depends(get_db)
):
    """
    Compare plusieurs fournisseurs sur les mêmes métriques.
    """
    
    ids = [int(id.strip()) for id in supplier_ids.split(",")]
    
    logger.info(f"⚖️ Comparaison fournisseurs {ids}")
    
    comparisons = []
    
    for supplier_id in ids:
        perf = get_supplier_performance(supplier_id, days, db)
        
        if not perf.get("no_data"):
            comparisons.append({
                "supplier_id": supplier_id,
                "supplier_name": perf["supplier_name"],
                "global_score": perf["score"]["global_score"],
                "total_orders": perf["orders"]["total"],
                "total_amount": perf["financial"]["total_amount"],
                "avg_delivery_days": perf["delivery"]["avg_days"],
                "conformity_rate": perf["quality"]["conformity_rate"],
                "avg_price_variance": perf["quality"]["avg_price_variance"]
            })
    
    logger.info(f"   ✅ {len(comparisons)} fournisseurs comparés")
    
    return {
        "period_days": days,
        "suppliers_compared": len(comparisons),
        "comparison": comparisons
    }
