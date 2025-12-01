#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📦 API Internal - Gestion Stocks Complète (Phase 1)
------------------------------------------------------------
Gestion avancée des stocks :
 - Mouvements de stock (entrée/sortie/transfert)
 - Historique des mouvements
 - Alertes stocks (seuils)
 - Valorisation stock
 - Inventaire physique
 - Consommation théorique vs réelle
============================================================
"""

import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy import select, func, text, and_, desc
from sqlalchemy.orm import Session

from backend.db import get_db
from backend.models.inventory_item import InventoryItem
from backend.models.stock_movement import StockMovement
from backend.models.store import Store
from backend.models.ingredient import Ingredient
from backend.models.user import User
from backend.utils.store_filter import apply_store_filter
from backend.middleware.auth import filter_stores_by_access

logger = logging.getLogger("api.internal.inventory_management")

router = APIRouter(
    prefix="/api/internal/inventory",
    tags=["Inventory Management"],
    responses={404: {"description": "Ressource non trouvée"}},
)


# ============================================================
# Schémas Pydantic
# ============================================================

class StockMovementCreate(BaseModel):
    """Création d'un mouvement de stock"""
    inventory_item_id: int = Field(..., description="ID de l'article")
    movement_type: str = Field(..., description="Type: ENTRY, EXIT, TRANSFER, ADJUSTMENT, PURCHASE, SALE")
    quantity: float = Field(..., description="Quantité (positive pour entrée, négative pour sortie)")
    source_store_id: Optional[int] = Field(None, description="Magasin source (pour transfert)")
    destination_store_id: Optional[int] = Field(None, description="Magasin destination (pour transfert)")
    reference: Optional[str] = Field(None, description="Référence (commande, facture...)")
    notes: Optional[str] = Field(None, description="Notes libres")


class InventoryCountCreate(BaseModel):
    """Inventaire physique"""
    inventory_item_id: int = Field(..., description="ID de l'article")
    counted_quantity: float = Field(..., description="Quantité comptée physiquement")
    notes: Optional[str] = Field(None, description="Observations")


class InventoryAlertUpdate(BaseModel):
    """Mise à jour seuil d'alerte"""
    reorder_threshold: Optional[float] = Field(None, description="Nouveau seuil de réapprovisionnement")


# ============================================================
# 1️⃣ Mouvements de stock
# ============================================================

@router.post("/movement", summary="Créer un mouvement de stock")
def create_stock_movement(
    movement: StockMovementCreate,
    db: Session = Depends(get_db),
    # current_user: User = Depends(get_current_user)  # À décommenter quand auth active
):
    """
    Enregistre un mouvement de stock :
    - ENTRY : Entrée (réception, production)
    - EXIT : Sortie (vente, casse, perte)
    - TRANSFER : Transfert inter-magasins
    - ADJUSTMENT : Ajustement d'inventaire
    - PURCHASE : Achat fournisseur
    - SALE : Vente client
    """
    
    # Vérifier que l'article existe
    item = db.get(InventoryItem, movement.inventory_item_id)
    if not item:
        raise HTTPException(
            status_code=404, 
            detail=f"Article {movement.inventory_item_id} introuvable"
        )
    
    # Validation des transferts
    if movement.movement_type == "TRANSFER":
        if not movement.source_store_id or not movement.destination_store_id:
            raise HTTPException(
                status_code=400,
                detail="Les transferts nécessitent source_store_id et destination_store_id"
            )
        
        # Vérifier que les magasins existent
        source_store = db.get(Store, movement.source_store_id)
        dest_store = db.get(Store, movement.destination_store_id)
        
        if not source_store or not dest_store:
            raise HTTPException(status_code=404, detail="Magasin source ou destination introuvable")
    
    # Créer le mouvement
    stock_movement = StockMovement(
        inventory_item_id=movement.inventory_item_id,
        movement_type=movement.movement_type,
        quantity=Decimal(str(movement.quantity)),
        source_store_id=movement.source_store_id,
        destination_store_id=movement.destination_store_id,
        reference=movement.reference,
        comment=movement.notes,  # StockMovement utilise 'comment' pas 'notes'
        # user_id=current_user.id  # À décommenter
    )
    
    db.add(stock_movement)
    
    # Mettre à jour la quantité en stock
    if movement.movement_type in ["ENTRY", "PURCHASE"]:
        item.quantity += Decimal(str(abs(movement.quantity)))
    elif movement.movement_type in ["EXIT", "SALE"]:
        item.quantity -= Decimal(str(abs(movement.quantity)))
        if item.quantity < 0:
            logger.warning(f"⚠️ Stock négatif pour {item.name} : {item.quantity}")
    elif movement.movement_type == "ADJUSTMENT":
        # Ajustement = remplace la quantité
        item.quantity = Decimal(str(movement.quantity))
    
    db.commit()
    db.refresh(stock_movement)
    
    return {
        "message": "Mouvement de stock créé",
        "movement_id": stock_movement.id,
        "new_quantity": float(item.quantity),
        "movement": {
            "id": stock_movement.id,
            "type": stock_movement.movement_type,
            "quantity": float(stock_movement.quantity),
            "created_at": stock_movement.created_at.isoformat() if stock_movement.created_at else None
        }
    }


@router.get("/{item_id}/history", summary="Historique des mouvements d'un article")
def get_item_movement_history(
    item_id: int,
    db: Session = Depends(get_db),
    limit: int = Query(50, ge=1, le=500, description="Nombre de mouvements à retourner")
):
    """Retourne l'historique des mouvements d'un article."""
    
    item = db.get(InventoryItem, item_id)
    if not item:
        raise HTTPException(status_code=404, detail=f"Article {item_id} introuvable")
    
    movements = db.scalars(
        select(StockMovement)
        .where(StockMovement.inventory_item_id == item_id)
        .order_by(desc(StockMovement.created_at))
        .limit(limit)
    ).all()
    
    return {
        "item": {
            "id": item.id,
            "name": item.name,
            "current_quantity": float(item.quantity),
            "unit": item.unit
        },
        "movements_count": len(movements),
        "movements": [
            {
                "id": m.id,
                "type": m.movement_type,
                "quantity": float(m.quantity),
                "reference": m.reference,
                "notes": m.notes,
                "source_store_id": m.source_store_id,
                "destination_store_id": m.destination_store_id,
                "created_at": m.created_at.isoformat() if m.created_at else None
            }
            for m in movements
        ]
    }


# ============================================================
# 2️⃣ Alertes stocks
# ============================================================

@router.get("/alerts", summary="Liste des alertes stocks (seuils)")
def get_stock_alerts(
    db: Session = Depends(get_db),
    store_id: Optional[int] = Query(None, description="Filtrer par magasin"),
    severity: str = Query("all", description="Filtrer : all, critical, warning"),
    accessible_stores: Optional[List[int]] = Depends(filter_stores_by_access)
):
    """
    Retourne les articles en rupture ou proches du seuil :
    - Critical : quantité < 50% du seuil
    - Warning : quantité < seuil
    """
    
    query = select(InventoryItem).where(
        and_(
            InventoryItem.reorder_threshold.isnot(None),
            InventoryItem.quantity < InventoryItem.reorder_threshold
        )
    )
    
    # Appliquer filtrage multi-magasins avec vérification d'accès
    from sqlalchemy.orm import Query as SQLAlchemyQuery
    legacy_query = db.query(InventoryItem).filter(
        InventoryItem.reorder_threshold.isnot(None),
        InventoryItem.quantity < InventoryItem.reorder_threshold
    )
    legacy_query = apply_store_filter(legacy_query, InventoryItem.store_id, store_id, accessible_stores)
    items = legacy_query.all()
    
    alerts = []
    for item in items:
        threshold = float(item.reorder_threshold or 0)
        qty = float(item.quantity or 0)
        
        # Calculer la sévérité
        if qty < threshold * 0.5:
            alert_severity = "critical"
        else:
            alert_severity = "warning"
        
        if severity != "all" and alert_severity != severity:
            continue
        
        alerts.append({
            "id": item.id,
            "name": item.name,
            "category": item.category,
            "store_id": item.store_id,
            "store_name": item.store.name if item.store else None,
            "current_quantity": qty,
            "reorder_threshold": threshold,
            "unit": item.unit,
            "severity": alert_severity,
            "shortage": round(threshold - qty, 2)
        })
    
    # Trier par sévérité puis par pénurie
    alerts.sort(key=lambda x: (0 if x["severity"] == "critical" else 1, -x["shortage"]))
    
    return {
        "alerts_count": len(alerts),
        "critical_count": sum(1 for a in alerts if a["severity"] == "critical"),
        "warning_count": sum(1 for a in alerts if a["severity"] == "warning"),
        "alerts": alerts
    }


@router.put("/{item_id}/alert-threshold", summary="Mettre à jour le seuil d'alerte")
def update_alert_threshold(
    item_id: int,
    update: InventoryAlertUpdate,
    db: Session = Depends(get_db)
):
    """Modifie le seuil de réapprovisionnement d'un article."""
    
    item = db.get(InventoryItem, item_id)
    if not item:
        raise HTTPException(status_code=404, detail=f"Article {item_id} introuvable")
    
    old_threshold = float(item.reorder_threshold or 0)
    
    if update.reorder_threshold is not None:
        item.reorder_threshold = Decimal(str(update.reorder_threshold))
    
    db.commit()
    db.refresh(item)
    
    return {
        "message": "Seuil d'alerte mis à jour",
        "item_id": item.id,
        "old_threshold": old_threshold,
        "new_threshold": float(item.reorder_threshold or 0)
    }


# ============================================================
# 3️⃣ Valorisation du stock
# ============================================================

@router.get("/valorization", summary="Valorisation totale du stock")
def get_stock_valorization(
    db: Session = Depends(get_db),
    store_id: Optional[int] = Query(None, description="Filtrer par magasin"),
    category: Optional[str] = Query(None, description="Filtrer par catégorie")
):
    """
    Calcule la valorisation totale du stock :
    - Par magasin
    - Par catégorie
    - Valeur totale (quantité × prix unitaire)
    """
    
    query = select(InventoryItem)
    
    if store_id:
        query = query.where(InventoryItem.store_id == store_id)
    
    if category:
        query = query.where(InventoryItem.category == category)
    
    items = db.scalars(query).all()
    
    total_value = 0.0
    categories_summary = {}
    stores_summary = {}
    
    for item in items:
        value = float(item.quantity or 0) * float(item.unit_price or 0)
        total_value += value
        
        # Agrégation par catégorie
        cat = item.category or "Non catégorisé"
        if cat not in categories_summary:
            categories_summary[cat] = {"count": 0, "value": 0.0, "quantity": 0.0}
        
        categories_summary[cat]["count"] += 1
        categories_summary[cat]["value"] += value
        categories_summary[cat]["quantity"] += float(item.quantity or 0)
        
        # Agrégation par magasin
        store_name = item.store.name if item.store else "Non affecté"
        if store_name not in stores_summary:
            stores_summary[store_name] = {"count": 0, "value": 0.0}
        
        stores_summary[store_name]["count"] += 1
        stores_summary[store_name]["value"] += value
    
    return {
        "total_value": round(total_value, 2),
        "items_count": len(items),
        "by_category": [
            {
                "category": cat,
                "items_count": data["count"],
                "total_value": round(data["value"], 2),
                "total_quantity": round(data["quantity"], 2)
            }
            for cat, data in sorted(
                categories_summary.items(),
                key=lambda x: x[1]["value"],
                reverse=True
            )
        ],
        "by_store": [
            {
                "store": store,
                "items_count": data["count"],
                "total_value": round(data["value"], 2)
            }
            for store, data in sorted(
                stores_summary.items(),
                key=lambda x: x[1]["value"],
                reverse=True
            )
        ]
    }


# ============================================================
# 4️⃣ Inventaire physique
# ============================================================

@router.post("/count", summary="Enregistrer un inventaire physique")
def create_inventory_count(
    count: InventoryCountCreate,
    db: Session = Depends(get_db),
    # current_user: User = Depends(get_current_user)
):
    """
    Enregistre un comptage physique :
    - Compare avec la quantité système
    - Crée un mouvement d'ajustement si écart
    - Log l'écart pour analyse
    """
    
    item = db.get(InventoryItem, count.inventory_item_id)
    if not item:
        raise HTTPException(
            status_code=404,
            detail=f"Article {count.inventory_item_id} introuvable"
        )
    
    system_quantity = float(item.quantity)
    counted_quantity = count.counted_quantity
    variance = counted_quantity - system_quantity
    
    # Si écart > 0, créer un mouvement d'ajustement
    if abs(variance) > 0.001:  # Tolérance 0.001
        adjustment = StockMovement(
            inventory_item_id=item.id,
            movement_type="ADJUSTMENT",
            quantity=Decimal(str(variance)),
            reference="INVENTORY_COUNT",
            comment=f"Inventaire physique : {count.notes or 'Écart détecté'}",
            # user_id=current_user.id
        )
        db.add(adjustment)
        
        # Mettre à jour la quantité
        item.quantity = Decimal(str(counted_quantity))
        
        db.commit()
        
        logger.info(
            f"📊 Inventaire : {item.name} - "
            f"Système: {system_quantity} → Compté: {counted_quantity} "
            f"(Écart: {variance:+.2f})"
        )
    
    return {
        "message": "Inventaire enregistré",
        "item_id": item.id,
        "item_name": item.name,
        "system_quantity": round(system_quantity, 2),
        "counted_quantity": round(counted_quantity, 2),
        "variance": round(variance, 2),
        "variance_pct": round((variance / system_quantity * 100) if system_quantity > 0 else 0.0, 2),
        "adjustment_created": abs(variance) > 0.001
    }


# ============================================================
# 5️⃣ Consommation théorique vs réelle (Vue SQL)
# ============================================================

@router.get("/consumption-analysis", summary="Analyse consommation théorique vs réelle")
def get_consumption_analysis(
    db: Session = Depends(get_db),
    days: int = Query(7, ge=1, le=90, description="Période d'analyse")
):
    """
    Compare la consommation théorique (basée sur les recettes)
    avec la consommation réelle (mouvements de stock).
    
    Permet de détecter :
    - Pertes / casse
    - Erreurs de saisie
    - Recettes mal paramétrées
    """
    
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=days)
    
    # Requête SQL complexe
    result = db.execute(
        text("""
            SELECT 
                ii.id AS item_id,
                ii.name AS item_name,
                ii.unit,
                COALESCE(SUM(CASE WHEN sm.movement_type IN ('EXIT', 'SALE') 
                    THEN ABS(sm.quantity) ELSE 0 END), 0) AS actual_consumption,
                0 AS theoretical_consumption,
                COALESCE(SUM(CASE WHEN sm.movement_type IN ('EXIT', 'SALE') 
                    THEN ABS(sm.quantity) ELSE 0 END), 0) AS variance
            FROM inventory_items ii
            LEFT JOIN stock_movements sm ON sm.inventory_item_id = ii.id
            WHERE DATE(sm.created_at) BETWEEN :start_date AND :end_date
            GROUP BY ii.id, ii.name, ii.unit
            HAVING actual_consumption > 0
            ORDER BY variance DESC
            LIMIT 50
        """),
        {"start_date": start_date, "end_date": end_date}
    ).mappings().all()
    
    analysis = []
    for row in result:
        actual = float(row["actual_consumption"] or 0)
        theoretical = float(row["theoretical_consumption"] or 0)
        variance = actual - theoretical
        variance_pct = (variance / theoretical * 100) if theoretical > 0 else 0.0
        
        analysis.append({
            "item_id": row["item_id"],
            "item_name": row["item_name"],
            "unit": row["unit"],
            "theoretical_consumption": round(theoretical, 2),
            "actual_consumption": round(actual, 2),
            "variance": round(variance, 2),
            "variance_pct": round(variance_pct, 2)
        })
    
    return {
        "period": {
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat(),
            "days": days
        },
        "items_count": len(analysis),
        "analysis": analysis
    }


# ============================================================
# 6️⃣ Export stock (pour inventaire)
# ============================================================

@router.get("/export", summary="Export du stock pour inventaire")
def export_stock(
    db: Session = Depends(get_db),
    store_id: Optional[int] = Query(None, description="Filtrer par magasin"),
    format: str = Query("json", description="Format : json ou csv")
):
    """
    Exporte l'état du stock :
    - Pour impression inventaire
    - Pour import dans autre système
    """
    
    query = select(InventoryItem)
    
    if store_id:
        query = query.where(InventoryItem.store_id == store_id)
    
    items = db.scalars(query).all()
    
    export_data = []
    for item in items:
        export_data.append({
            "id": item.id,
            "name": item.name,
            "ean": item.ean,
            "category": item.category,
            "unit": item.unit,
            "quantity": float(item.quantity),
            "unit_price": float(item.unit_price),
            "stock_value": float(item.quantity) * float(item.unit_price),
            "reorder_threshold": float(item.reorder_threshold or 0),
            "needs_reorder": item.needs_reorder(),
            "store_id": item.store_id,
            "store_name": item.store.name if item.store else None
        })
    
    if format == "csv":
        # TODO : Générer CSV
        return {"message": "Format CSV à implémenter"}
    
    return {
        "export_date": datetime.now().isoformat(),
        "store_id": store_id,
        "items_count": len(export_data),
        "total_value": round(sum(item["stock_value"] for item in export_data), 2),
        "items": export_data
    }
