#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📊 API Internal - Rapports Achats Avancés (Phase 3)
------------------------------------------------------------
Rapports analytiques sur les achats :
 - Coûts par période
 - Évolution prix ingrédients
 - ROI des prévisions
 - Optimisation commandes
 - Top produits achetés
============================================================
"""

import logging
from datetime import datetime, timedelta
from typing import Dict, List
from decimal import Decimal
from collections import defaultdict

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func, and_, desc, extract
from sqlalchemy.orm import Session

from backend.db import get_db
from backend.models.purchase import Purchase
from backend.models.supplier_order import SupplierOrder
from backend.models.ingredient import Ingredient
from backend.models.forecast_detail import ForecastDetail
from backend.models.menu_item import MenuItem
from backend.models.stock_movement import StockMovement

logger = logging.getLogger("api.internal.reports")

router = APIRouter(
    prefix="/api/internal/reports",
    tags=["Reports & Analytics"]
)


# ============================================================
# 1. ENDPOINT : Rapport coûts achats
# ============================================================

@router.get(
    "/purchase-costs",
    summary="💰 Coûts achats par période",
    description="Analyse des coûts d'achats sur une période"
)
def get_purchase_costs_report(
    start_date: str = Query(..., description="Date début (YYYY-MM-DD)"),
    end_date: str = Query(..., description="Date fin (YYYY-MM-DD)"),
    store_id: int | None = Query(None, description="Filtrer par magasin"),
    group_by: str = Query("month", description="Groupement (day, week, month)"),
    db: Session = Depends(get_db)
):
    """
    Rapport des coûts d'achats avec groupement temporel.
    
    group_by :
    - day : Par jour
    - week : Par semaine
    - month : Par mois
    """
    
    logger.info(f"💰 Rapport coûts achats {start_date} → {end_date}")
    
    start = datetime.fromisoformat(start_date)
    end = datetime.fromisoformat(end_date)
    
    # Query purchases
    query = select(Purchase).join(SupplierOrder).where(
        and_(
            Purchase.created_at >= start,
            Purchase.created_at <= end
        )
    )
    
    if store_id:
        query = query.where(SupplierOrder.store_id == store_id)
    
    purchases = db.scalars(query).all()
    
    # Grouper selon période
    grouped_costs = defaultdict(lambda: {"count": 0, "total_cost": 0.0, "items": []})
    
    for purchase in purchases:
        # Déterminer clé de groupement
        if group_by == "day":
            key = purchase.created_at.strftime("%Y-%m-%d")
        elif group_by == "week":
            key = purchase.created_at.strftime("%Y-W%W")
        else:  # month
            key = purchase.created_at.strftime("%Y-%m")
        
        grouped_costs[key]["count"] += 1
        grouped_costs[key]["total_cost"] += float(purchase.total_cost)
        grouped_costs[key]["items"].append({
            "ingredient_name": purchase.ingredient.name if purchase.ingredient else None,
            "quantity": float(purchase.quantity),
            "unit_cost": float(purchase.unit_cost),
            "total_cost": float(purchase.total_cost)
        })
    
    # Convertir en liste triée
    timeline = []
    for period, data in sorted(grouped_costs.items()):
        timeline.append({
            "period": period,
            "count": data["count"],
            "total_cost": round(data["total_cost"], 2),
            "avg_cost": round(data["total_cost"] / data["count"], 2) if data["count"] > 0 else 0,
            "items": data["items"][:5]  # Top 5 items
        })
    
    # Totaux
    total_cost = sum(t["total_cost"] for t in timeline)
    total_purchases = sum(t["count"] for t in timeline)
    
    logger.info(f"   ✅ {len(timeline)} périodes, coût total={total_cost:.2f}€")
    
    return {
        "period": {
            "start_date": start_date,
            "end_date": end_date,
            "group_by": group_by
        },
        "summary": {
            "total_cost": round(total_cost, 2),
            "total_purchases": total_purchases,
            "avg_purchase_cost": round(total_cost / total_purchases, 2) if total_purchases > 0 else 0,
            "periods_count": len(timeline)
        },
        "timeline": timeline
    }


# ============================================================
# 2. ENDPOINT : Évolution prix ingrédients
# ============================================================

@router.get(
    "/price-evolution",
    summary="📈 Évolution prix ingrédients",
    description="Suivi de l'évolution des prix unitaires"
)
def get_price_evolution(
    ingredient_id: int | None = Query(None, description="Ingrédient spécifique"),
    months: int = Query(12, description="Nombre de mois"),
    top_n: int = Query(10, description="Top N ingrédients si pas de filtre"),
    db: Session = Depends(get_db)
):
    """
    Évolution des prix unitaires des ingrédients.
    
    Si ingredient_id fourni : historique détaillé de cet ingrédient
    Sinon : top N ingrédients avec plus grande variation de prix
    """
    
    logger.info(f"📈 Évolution prix (ingredient={ingredient_id}, months={months})")
    
    start_date = datetime.now() - timedelta(days=30 * months)
    
    if ingredient_id:
        # Historique d'un ingrédient
        purchases = db.scalars(
            select(Purchase).where(
                and_(
                    Purchase.ingredient_id == ingredient_id,
                    Purchase.created_at >= start_date
                )
            ).order_by(Purchase.created_at)
        ).all()
        
        if not purchases:
            raise HTTPException(status_code=404, detail="Aucun achat trouvé")
        
        ingredient = db.get(Ingredient, ingredient_id)
        
        history = []
        for p in purchases:
            history.append({
                "date": p.created_at.strftime("%Y-%m-%d"),
                "unit_price": float(p.unit_cost),
                "quantity": float(p.quantity),
                "supplier_order_id": p.supplier_order_id
            })
        
        # Stats
        prices = [float(p.unit_cost) for p in purchases]
        min_price = min(prices)
        max_price = max(prices)
        avg_price = sum(prices) / len(prices)
        variation = ((max_price - min_price) / min_price * 100) if min_price > 0 else 0
        
        return {
            "ingredient_id": ingredient_id,
            "ingredient_name": ingredient.name if ingredient else None,
            "period_months": months,
            "stats": {
                "min_price": round(min_price, 2),
                "max_price": round(max_price, 2),
                "avg_price": round(avg_price, 2),
                "current_price": round(prices[-1], 2),
                "variation_percent": round(variation, 2),
                "purchases_count": len(purchases)
            },
            "history": history
        }
    
    else:
        # Top N ingrédients avec plus grande variation
        purchases = db.scalars(
            select(Purchase).where(Purchase.created_at >= start_date)
        ).all()
        
        # Grouper par ingrédient
        by_ingredient = defaultdict(list)
        for p in purchases:
            if p.ingredient_id:
                by_ingredient[p.ingredient_id].append(float(p.unit_cost))
        
        # Calculer variations
        variations = []
        for ing_id, prices in by_ingredient.items():
            if len(prices) < 2:
                continue
            
            min_p = min(prices)
            max_p = max(prices)
            variation = ((max_p - min_p) / min_p * 100) if min_p > 0 else 0
            
            ingredient = db.get(Ingredient, ing_id)
            
            variations.append({
                "ingredient_id": ing_id,
                "ingredient_name": ingredient.name if ingredient else None,
                "min_price": round(min_p, 2),
                "max_price": round(max_p, 2),
                "avg_price": round(sum(prices) / len(prices), 2),
                "variation_percent": round(variation, 2),
                "purchases_count": len(prices)
            })
        
        # Trier par variation décroissante
        variations.sort(key=lambda x: x["variation_percent"], reverse=True)
        
        logger.info(f"   ✅ {len(variations)} ingrédients analysés")
        
        return {
            "period_months": months,
            "ingredients_analyzed": len(variations),
            "top_variations": variations[:top_n]
        }


# ============================================================
# 3. ENDPOINT : ROI des prévisions
# ============================================================

@router.get(
    "/forecast-roi",
    summary="💡 ROI des prévisions",
    description="Analyse du retour sur investissement des prévisions"
)
def get_forecast_roi(
    days: int = Query(30, description="Période d'analyse"),
    store_id: int | None = Query(None, description="Magasin"),
    db: Session = Depends(get_db)
):
    """
    Calcule le ROI des prévisions.
    
    Logique :
    - Économies : réduction gaspillage grâce aux prévisions précises
    - Coûts : ruptures évitées (perte de CA évitée)
    - ROI = (Gains - Coûts prévisions) / Coûts prévisions
    """
    
    logger.info(f"💡 ROI prévisions sur {days} jours")
    
    start_date = datetime.now() - timedelta(days=days)
    
    # Récupérer prévisions
    query = select(ForecastDetail).where(
        ForecastDetail.date >= start_date
    )
    
    if store_id:
        query = query.where(ForecastDetail.store_id == store_id)
    
    forecasts = db.scalars(query).all()
    
    if not forecasts:
        return {
            "period_days": days,
            "no_data": True
        }
    
    # Simuler économies (hypothétiques)
    # Dans un vrai système, on comparerait avec données réelles de ventes
    
    total_forecasted_quantity = sum(float(f.predicted_quantity) for f in forecasts)
    
    # Hypothèse : 10% de gaspillage évité grâce aux prévisions
    avg_item_price = 12.0  # Prix moyen menu item
    waste_avoided = total_forecasted_quantity * 0.10 * avg_item_price
    
    # Hypothèse : 5% de ruptures évitées
    stockout_avoided = total_forecasted_quantity * 0.05 * avg_item_price
    
    total_gains = waste_avoided + stockout_avoided
    
    # Coûts prévisions (hypothétique : infrastructure + temps)
    forecast_cost = 500  # Coût mensuel infrastructure ML
    
    roi = ((total_gains - forecast_cost) / forecast_cost * 100) if forecast_cost > 0 else 0
    
    logger.info(f"   ✅ ROI calculé : {roi:.1f}%")
    
    return {
        "period_days": days,
        "summary": {
            "total_forecasts": len(forecasts),
            "total_forecasted_quantity": round(total_forecasted_quantity, 0),
            "waste_avoided_euros": round(waste_avoided, 2),
            "stockout_avoided_euros": round(stockout_avoided, 2),
            "total_gains": round(total_gains, 2),
            "forecast_cost": forecast_cost,
            "roi_percent": round(roi, 1)
        },
        "note": "Calculs basés sur hypothèses : 10% gaspillage évité, 5% ruptures évitées"
    }


# ============================================================
# 4. ENDPOINT : Top produits achetés
# ============================================================

@router.get(
    "/top-purchases",
    summary="🔝 Top produits achetés",
    description="Classement des produits les plus achetés"
)
def get_top_purchases(
    days: int = Query(30, description="Période"),
    limit: int = Query(20, description="Nombre de résultats"),
    metric: str = Query("cost", description="Métrique (cost, quantity, frequency)"),
    store_id: int | None = Query(None, description="Magasin"),
    db: Session = Depends(get_db)
):
    """
    Top produits achetés selon métrique.
    
    Métriques :
    - cost : Montant total acheté
    - quantity : Quantité totale
    - frequency : Nombre d'achats
    """
    
    logger.info(f"🔝 Top achats (metric={metric}, days={days})")
    
    start_date = datetime.now() - timedelta(days=days)
    
    query = select(Purchase).join(SupplierOrder).where(
        Purchase.created_at >= start_date
    )
    
    if store_id:
        query = query.where(SupplierOrder.store_id == store_id)
    
    purchases = db.scalars(query).all()
    
    # Grouper par ingrédient
    by_ingredient = defaultdict(lambda: {"count": 0, "total_quantity": 0.0, "total_cost": 0.0})
    
    for p in purchases:
        if p.ingredient_id:
            by_ingredient[p.ingredient_id]["count"] += 1
            by_ingredient[p.ingredient_id]["total_quantity"] += float(p.quantity)
            by_ingredient[p.ingredient_id]["total_cost"] += float(p.total_cost)
    
    # Convertir en liste
    top_list = []
    for ing_id, data in by_ingredient.items():
        ingredient = db.get(Ingredient, ing_id)
        
        top_list.append({
            "ingredient_id": ing_id,
            "ingredient_name": ingredient.name if ingredient else None,
            "unit": ingredient.unit if ingredient else None,
            "purchases_count": data["count"],
            "total_quantity": round(data["total_quantity"], 2),
            "total_cost": round(data["total_cost"], 2),
            "avg_unit_cost": round(data["total_cost"] / data["total_quantity"], 2) 
                           if data["total_quantity"] > 0 else 0
        })
    
    # Trier selon métrique
    if metric == "cost":
        top_list.sort(key=lambda x: x["total_cost"], reverse=True)
    elif metric == "quantity":
        top_list.sort(key=lambda x: x["total_quantity"], reverse=True)
    else:  # frequency
        top_list.sort(key=lambda x: x["purchases_count"], reverse=True)
    
    top_list = top_list[:limit]
    
    logger.info(f"   ✅ Top {len(top_list)} produits")
    
    return {
        "period_days": days,
        "metric": metric,
        "total_products": len(by_ingredient),
        "top_products": top_list
    }


# ============================================================
# 5. ENDPOINT : Optimisation des commandes
# ============================================================

@router.get(
    "/order-optimization",
    summary="🎯 Optimisation commandes",
    description="Suggestions d'optimisation des commandes"
)
def get_order_optimization(
    days: int = Query(90, description="Période d'analyse"),
    store_id: int | None = Query(None, description="Magasin"),
    db: Session = Depends(get_db)
):
    """
    Analyse pour optimiser les commandes.
    
    Suggestions :
    - Consolidation commandes (réduire fréquence)
    - Quantités optimales
    - Fournisseurs alternatifs
    """
    
    logger.info(f"🎯 Optimisation commandes (days={days})")
    
    start_date = datetime.now() - timedelta(days=days)
    
    query = select(SupplierOrder).where(
        SupplierOrder.created_at >= start_date
    )
    
    if store_id:
        query = query.where(SupplierOrder.store_id == store_id)
    
    orders = db.scalars(query).all()
    
    if not orders:
        return {"period_days": days, "no_data": True}
    
    # Analyse par fournisseur
    by_supplier = defaultdict(lambda: {"orders": [], "total_cost": 0.0})
    
    for order in orders:
        by_supplier[order.supplier_id]["orders"].append(order)
        by_supplier[order.supplier_id]["total_cost"] += float(order.total_cost)
    
    recommendations = []
    
    for supplier_id, data in by_supplier.items():
        supplier = db.get(Supplier, supplier_id)
        
        orders_count = len(data["orders"])
        avg_order_cost = data["total_cost"] / orders_count if orders_count > 0 else 0
        
        # Fréquence moyenne entre commandes
        if orders_count > 1:
            dates = sorted([o.created_at for o in data["orders"]])
            intervals = [(dates[i+1] - dates[i]).days for i in range(len(dates)-1)]
            avg_interval = sum(intervals) / len(intervals) if intervals else 0
        else:
            avg_interval = None
        
        # Recommandations
        recommendation = {
            "supplier_id": supplier_id,
            "supplier_name": supplier.name if supplier else None,
            "orders_count": orders_count,
            "total_cost": round(data["total_cost"], 2),
            "avg_order_cost": round(avg_order_cost, 2),
            "avg_interval_days": round(avg_interval, 1) if avg_interval else None,
            "suggestions": []
        }
        
        # Si petites commandes fréquentes
        if avg_order_cost < 200 and avg_interval and avg_interval < 7:
            recommendation["suggestions"].append({
                "type": "consolidation",
                "priority": "MEDIUM",
                "message": f"Consolidez les commandes : {orders_count} petites commandes ({avg_order_cost:.0f}€) tous les {avg_interval:.0f}j. Envisagez commandes bimensuelles pour réduire coûts logistiques."
            })
        
        # Si montant moyen élevé
        if avg_order_cost > 1000:
            recommendation["suggestions"].append({
                "type": "splitting",
                "priority": "LOW",
                "message": f"Commandes importantes ({avg_order_cost:.0f}€). Vérifiez si fractionnement possible pour améliorer flux de trésorerie."
            })
        
        recommendations.append(recommendation)
    
    logger.info(f"   ✅ {len(recommendations)} fournisseurs analysés")
    
    return {
        "period_days": days,
        "suppliers_analyzed": len(recommendations),
        "recommendations": recommendations
    }
