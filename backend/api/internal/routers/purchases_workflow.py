#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📦 API Internal - Workflow Achats Complet (Phase 2)
------------------------------------------------------------
Gestion complète du workflow d'achats fournisseurs :
 - Créer commande (DRAFT)
 - Envoyer au fournisseur (SENT)
 - Confirmer (CONFIRMED)
 - Réceptionner avec écarts (RECEIVED)
 - Rapport d'écarts
 - Liste commandes en attente
============================================================
"""

import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy import select, func, and_, or_, desc
from sqlalchemy.orm import Session

from backend.db import get_db
from backend.models.supplier_order import SupplierOrder
from backend.models.supplier import Supplier
from backend.models.store import Store
from backend.models.purchase import Purchase
from backend.models.supplier_item import SupplierItem
from backend.models.reception_detail import ReceptionDetail
from backend.models.inventory_item import InventoryItem
from backend.models.stock_movement import StockMovement
from backend.models.ingredient import Ingredient
from backend.scripts.auto_purchase_suggestions import get_purchase_suggestions_api

logger = logging.getLogger("api.internal.purchases_workflow")

router = APIRouter(
    prefix="/api/internal/purchases",
    tags=["Purchases Workflow"],
    responses={404: {"description": "Ressource non trouvée"}},
)


# ============================================================
# Schémas Pydantic
# ============================================================

class PurchaseLineCreate(BaseModel):
    """Ligne de commande fournisseur"""
    supplier_item_id: Optional[int] = Field(None, description="ID article fournisseur")
    ingredient_id: Optional[int] = Field(None, description="ID ingrédient")
    quantity: float = Field(..., gt=0, description="Quantité commandée")
    unit_price: float = Field(..., ge=0, description="Prix unitaire")


class SupplierOrderCreate(BaseModel):
    """Création d'une commande fournisseur"""
    supplier_id: int = Field(..., description="ID du fournisseur")
    store_id: Optional[int] = Field(None, description="ID du magasin")
    order_date: Optional[datetime] = Field(None, description="Date de commande")
    lines: List[PurchaseLineCreate] = Field(..., description="Lignes de la commande")
    notes: Optional[str] = Field(None, description="Notes")


class ReceptionLineInput(BaseModel):
    """Ligne de réception"""
    supplier_item_id: Optional[int] = None
    ingredient_id: Optional[int] = None
    quantity_ordered: float
    quantity_received: float
    unit_price_ordered: float
    unit_price_invoiced: Optional[float] = None
    condition: str = Field("OK", description="OK, DAMAGED, WRONG_PRODUCT, EXPIRED, MISSING")
    notes: Optional[str] = None


class ReceptionInput(BaseModel):
    """Données de réception complète"""
    lines: List[ReceptionLineInput] = Field(..., description="Lignes reçues")
    reception_notes: Optional[str] = Field(None, description="Notes générales")


# ============================================================
# 1️⃣ Créer une commande fournisseur (DRAFT)
# ============================================================

@router.post("/orders", summary="Créer une commande fournisseur")
def create_supplier_order(
    order_data: SupplierOrderCreate,
    db: Session = Depends(get_db),
    # current_user: User = Depends(get_current_user)
):
    """
    Crée une commande fournisseur en statut DRAFT.
    La commande peut être modifiée avant envoi.
    """
    
    # Vérifier que le fournisseur existe
    supplier = db.get(Supplier, order_data.supplier_id)
    if not supplier:
        raise HTTPException(status_code=404, detail=f"Fournisseur {order_data.supplier_id} introuvable")
    
    # Vérifier le magasin si spécifié
    if order_data.store_id:
        store = db.get(Store, order_data.store_id)
        if not store:
            raise HTTPException(status_code=404, detail=f"Magasin {order_data.store_id} introuvable")
    
    # Créer la commande
    order = SupplierOrder(
        supplier_id=order_data.supplier_id,
        store_id=order_data.store_id,
        order_date=order_data.order_date or datetime.now(),
        status="DRAFT",
        total_amount=Decimal("0.00")
    )
    
    db.add(order)
    db.flush()  # Pour obtenir l'ID
    
    # Créer les lignes de commande
    total = Decimal("0.00")
    for line in order_data.lines:
        # Vérifier que l'article ou l'ingrédient existe
        if line.supplier_item_id:
            supplier_item = db.get(SupplierItem, line.supplier_item_id)
            if not supplier_item:
                raise HTTPException(
                    status_code=404,
                    detail=f"Article fournisseur {line.supplier_item_id} introuvable"
                )
        
        if line.ingredient_id:
            ingredient = db.get(Ingredient, line.ingredient_id)
            if not ingredient:
                raise HTTPException(
                    status_code=404,
                    detail=f"Ingrédient {line.ingredient_id} introuvable"
                )
        
        # Créer la ligne d'achat
        purchase = Purchase(
            supplier_order_id=order.id,
            supplier_id=order_data.supplier_id,
            store_id=order_data.store_id,
            supplier_item_id=line.supplier_item_id,
            ingredient_id=line.ingredient_id,
            quantity=Decimal(str(line.quantity)),
            unit_cost=Decimal(str(line.unit_price)),
            total_cost=Decimal(str(line.quantity)) * Decimal(str(line.unit_price)),
            purchase_date=order.order_date
        )
        
        db.add(purchase)
        total += purchase.total_cost
    
    # Mettre à jour le montant total
    order.total_amount = total
    
    db.commit()
    db.refresh(order)
    
    logger.info(f"✅ Commande #{order.id} créée pour fournisseur {supplier.name} - Montant: {total}€")
    
    return {
        "message": "Commande créée en brouillon",
        "order_id": order.id,
        "status": order.status,
        "total_amount": float(order.total_amount),
        "lines_count": len(order_data.lines)
    }


# ============================================================
# 2️⃣ Envoyer la commande au fournisseur (SENT)
# ============================================================

@router.put("/orders/{order_id}/send", summary="Envoyer la commande au fournisseur")
def send_supplier_order(
    order_id: int,
    db: Session = Depends(get_db),
    # current_user: User = Depends(get_current_user)
):
    """
    Marque la commande comme envoyée au fournisseur.
    Change le statut de DRAFT à SENT.
    """
    
    order = db.get(SupplierOrder, order_id)
    if not order:
        raise HTTPException(status_code=404, detail=f"Commande {order_id} introuvable")
    
    if order.status != "DRAFT":
        raise HTTPException(
            status_code=400,
            detail=f"Impossible d'envoyer une commande en statut {order.status}"
        )
    
    # Vérifier qu'il y a au moins une ligne
    if not order.purchases or len(order.purchases) == 0:
        raise HTTPException(
            status_code=400,
            detail="Impossible d'envoyer une commande vide"
        )
    
    order.mark_sent()
    db.commit()
    
    logger.info(f"📤 Commande #{order_id} envoyée au fournisseur {order.supplier.name if order.supplier else 'N/A'}")
    
    return {
        "message": "Commande envoyée au fournisseur",
        "order_id": order.id,
        "status": order.status,
        "sent_at": order.sent_at.isoformat() if order.sent_at else None
    }


# ============================================================
# 3️⃣ Confirmer la commande (CONFIRMED)
# ============================================================

@router.put("/orders/{order_id}/confirm", summary="Confirmer la commande")
def confirm_supplier_order(
    order_id: int,
    db: Session = Depends(get_db),
    # current_user: User = Depends(get_current_user)
):
    """
    Marque la commande comme confirmée par le fournisseur.
    Change le statut de SENT à CONFIRMED.
    """
    
    order = db.get(SupplierOrder, order_id)
    if not order:
        raise HTTPException(status_code=404, detail=f"Commande {order_id} introuvable")
    
    if order.status not in ["SENT", "DRAFT"]:
        raise HTTPException(
            status_code=400,
            detail=f"Impossible de confirmer une commande en statut {order.status}"
        )
    
    order.mark_confirmed()
    db.commit()
    
    logger.info(f"✅ Commande #{order_id} confirmée par le fournisseur")
    
    return {
        "message": "Commande confirmée",
        "order_id": order.id,
        "status": order.status,
        "confirmed_at": order.confirmed_at.isoformat() if order.confirmed_at else None
    }


# ============================================================
# 4️⃣ Réceptionner la commande avec écarts (RECEIVED)
# ============================================================

@router.post("/orders/{order_id}/receive", summary="Réceptionner une commande")
def receive_supplier_order(
    order_id: int,
    reception: ReceptionInput,
    db: Session = Depends(get_db),
    # current_user: User = Depends(get_current_user)
):
    """
    Enregistre la réception d'une commande fournisseur :
    - Compare quantités commandées vs reçues
    - Compare prix commandés vs facturés
    - Enregistre la condition des produits
    - Met à jour les stocks si condition = OK
    - Crée des mouvements de stock
    """
    
    order = db.get(SupplierOrder, order_id)
    if not order:
        raise HTTPException(status_code=404, detail=f"Commande {order_id} introuvable")
    
    if order.status == "RECEIVED":
        raise HTTPException(
            status_code=400,
            detail="Cette commande a déjà été réceptionnée"
        )
    
    variances_detected = []
    stock_updated = []
    problems = []
    
    for line in reception.lines:
        # Créer le détail de réception
        detail = ReceptionDetail(
            supplier_order_id=order_id,
            supplier_item_id=line.supplier_item_id,
            ingredient_id=line.ingredient_id,
            quantity_ordered=Decimal(str(line.quantity_ordered)),
            quantity_received=Decimal(str(line.quantity_received)),
            unit_price_ordered=Decimal(str(line.unit_price_ordered)),
            unit_price_invoiced=Decimal(str(line.unit_price_invoiced)) if line.unit_price_invoiced else None,
            condition=line.condition,
            notes=line.notes,
            # received_by_user_id=current_user.id
        )
        
        # Calculer les écarts
        detail.calculate_variances()
        
        db.add(detail)
        
        # Détecter les écarts significatifs
        if detail.has_quantity_variance(tolerance=0.1):
            variances_detected.append({
                "ingredient_id": line.ingredient_id,
                "ordered": float(line.quantity_ordered),
                "received": float(line.quantity_received),
                "variance": float(detail.quantity_variance)
            })
        
        # Si produit problématique
        if detail.is_problematic():
            problems.append({
                "ingredient_id": line.ingredient_id,
                "condition": line.condition,
                "notes": line.notes
            })
        
        # Mettre à jour le stock si condition = OK
        if line.condition == "OK" and line.ingredient_id:
            # Chercher l'article d'inventaire
            inventory_item = db.scalar(
                select(InventoryItem).where(
                    and_(
                        InventoryItem.reference_type == "ingredient",
                        InventoryItem.store_id == order.store_id
                    )
                ).limit(1)
            )
            
            if not inventory_item:
                # Créer un nouvel article d'inventaire
                ingredient = db.get(Ingredient, line.ingredient_id)
                if ingredient:
                    inventory_item = InventoryItem(
                        name=ingredient.name,
                        unit=ingredient.unit or "unit",
                        unit_price=Decimal(str(line.unit_price_ordered)),
                        quantity=Decimal("0.000"),
                        reference_type="ingredient",
                        reference_name=ingredient.name,
                        store_id=order.store_id,
                        category="Matière première"
                    )
                    db.add(inventory_item)
                    db.flush()
            
            if inventory_item:
                # Mettre à jour le stock
                old_quantity = inventory_item.quantity
                inventory_item.quantity += Decimal(str(line.quantity_received))
                
                # Créer mouvement de stock
                movement = StockMovement(
                    inventory_item_id=inventory_item.id,
                    movement_type="PURCHASE",
                    quantity=Decimal(str(line.quantity_received)),
                    source_store_id=None,
                    destination_store_id=order.store_id,
                    reference=f"ORDER-{order_id}",
                    notes=f"Réception commande fournisseur #{order_id}"
                )
                db.add(movement)
                
                stock_updated.append({
                    "inventory_item_id": inventory_item.id,
                    "name": inventory_item.name,
                    "old_quantity": float(old_quantity),
                    "new_quantity": float(inventory_item.quantity)
                })
    
    # Marquer la commande comme reçue
    order.mark_received()  # user_id=current_user.id
    
    db.commit()
    
    logger.info(
        f"📦 Commande #{order_id} réceptionnée - "
        f"Écarts: {len(variances_detected)}, Problèmes: {len(problems)}, "
        f"Stocks mis à jour: {len(stock_updated)}"
    )
    
    return {
        "message": "Réception enregistrée",
        "order_id": order_id,
        "status": order.status,
        "received_at": order.received_at.isoformat() if order.received_at else None,
        "summary": {
            "lines_received": len(reception.lines),
            "variances_count": len(variances_detected),
            "problems_count": len(problems),
            "stock_updated_count": len(stock_updated)
        },
        "variances": variances_detected,
        "problems": problems,
        "stock_updated": stock_updated
    }


# ============================================================
# 5️⃣ Rapport d'écarts de réception
# ============================================================

@router.get("/orders/{order_id}/reception-report", summary="Rapport de réception avec écarts")
def get_reception_report(
    order_id: int,
    db: Session = Depends(get_db)
):
    """
    Retourne le rapport détaillé de réception d'une commande :
    - Écarts de quantité
    - Écarts de prix
    - Produits endommagés ou manquants
    """
    
    order = db.get(SupplierOrder, order_id)
    if not order:
        raise HTTPException(status_code=404, detail=f"Commande {order_id} introuvable")
    
    if order.status != "RECEIVED":
        raise HTTPException(
            status_code=400,
            detail="Cette commande n'a pas encore été réceptionnée"
        )
    
    # Récupérer les détails de réception
    details = db.scalars(
        select(ReceptionDetail).where(
            ReceptionDetail.supplier_order_id == order_id
        )
    ).all()
    
    report = {
        "order_id": order_id,
        "supplier_name": order.supplier.name if order.supplier else None,
        "received_at": order.received_at.isoformat() if order.received_at else None,
        "total_lines": len(details),
        "summary": {
            "ok_count": sum(1 for d in details if d.condition == "OK"),
            "damaged_count": sum(1 for d in details if d.condition == "DAMAGED"),
            "wrong_product_count": sum(1 for d in details if d.condition == "WRONG_PRODUCT"),
            "missing_count": sum(1 for d in details if d.condition == "MISSING"),
            "quantity_variances": sum(1 for d in details if d.has_quantity_variance()),
            "price_variances": sum(1 for d in details if d.has_price_variance())
        },
        "details": [d.as_dict() for d in details]
    }
    
    return report


# ============================================================
# 6️⃣ Liste des commandes en attente
# ============================================================

@router.get("/orders/pending", summary="Commandes en attente")
def get_pending_orders(
    db: Session = Depends(get_db),
    status: Optional[str] = Query(None, description="Filtrer par statut"),
    supplier_id: Optional[int] = Query(None, description="Filtrer par fournisseur")
):
    """
    Retourne les commandes en attente :
    - DRAFT : non envoyées
    - SENT : envoyées mais pas confirmées
    - CONFIRMED : confirmées mais pas reçues
    """
    
    query = select(SupplierOrder).where(
        SupplierOrder.status.in_(["DRAFT", "SENT", "CONFIRMED"])
    )
    
    if status:
        query = query.where(SupplierOrder.status == status)
    
    if supplier_id:
        query = query.where(SupplierOrder.supplier_id == supplier_id)
    
    query = query.order_by(desc(SupplierOrder.order_date))
    
    orders = db.scalars(query).all()
    
    return {
        "count": len(orders),
        "orders": [
            {
                **order.as_dict(),
                "lines_count": len(order.purchases) if order.purchases else 0
            }
            for order in orders
        ]
    }


# ============================================================
# 7️⃣ Annuler une commande
# ============================================================

@router.delete("/orders/{order_id}", summary="Annuler une commande")
def cancel_supplier_order(
    order_id: int,
    db: Session = Depends(get_db),
    # current_user: User = Depends(get_current_user)
):
    """Annule une commande fournisseur (statut CANCELLED)."""
    
    order = db.get(SupplierOrder, order_id)
    if not order:
        raise HTTPException(status_code=404, detail=f"Commande {order_id} introuvable")
    
    if order.status == "RECEIVED":
        raise HTTPException(
            status_code=400,
            detail="Impossible d'annuler une commande déjà réceptionnée"
        )
    
    order.cancel()
    db.commit()
    
    logger.info(f"❌ Commande #{order_id} annulée")
    
    return {
        "message": "Commande annulée",
        "order_id": order_id,
        "status": order.status
    }


# ============================================================
# 8️⃣ Détails d'une commande
# ============================================================

@router.get("/orders/{order_id}", summary="Détails d'une commande")
def get_order_details(
    order_id: int,
    db: Session = Depends(get_db)
):
    """Retourne tous les détails d'une commande fournisseur."""
    
    order = db.get(SupplierOrder, order_id)
    if not order:
        raise HTTPException(status_code=404, detail=f"Commande {order_id} introuvable")
    
    return {
        **order.as_dict(),
        "lines": [
            {
                "id": p.id,
                "ingredient_id": p.ingredient_id,
                "ingredient_name": p.ingredient.name if p.ingredient else None,
                "quantity": float(p.quantity),
                "unit_cost": float(p.unit_cost),
                "total_cost": float(p.total_cost)
            }
            for p in (order.purchases or [])
        ],
        "reception_details": [
            d.as_dict() for d in (order.reception_details or [])
        ] if order.status == "RECEIVED" else []
    }


# ============================================================
# 9. ENDPOINT : Suggestions d'achats automatiques
# ============================================================

@router.get(
    "/suggestions",
    summary="🤖 Suggestions d'achats automatiques",
    description="""
    Génère des suggestions de commandes fournisseurs basées sur :
    - Prévisions de ventes J+7
    - Stock actuel
    - Consommation théorique recettes
    - Marge de sécurité
    """
)
def get_auto_purchase_suggestions(
    days_ahead: int = Query(7, description="Nombre de jours à prévoir"),
    store_id: int | None = Query(None, description="ID du magasin (None = tous)"),
    safety_margin: float = Query(1.2, description="Marge de sécurité (1.2 = +20%)"),
    db: Session = Depends(get_db)
):
    """
    Retourne des suggestions d'achats basées sur les prévisions.
    
    Logique :
    1. Calcule consommation théorique sur J+days_ahead
    2. Compare avec stock actuel
    3. Génère suggestions si pénurie détectée
    4. Trie par urgence (HIGH/MEDIUM/LOW)
    
    Urgence :
    - HIGH : Stock < 50% du besoin
    - MEDIUM : Stock < 80% du besoin
    - LOW : Stock < 100% du besoin (avec marge)
    """
    
    logger.info(f"📊 Génération suggestions achats (J+{days_ahead}, store={store_id})")
    
    try:
        result = get_purchase_suggestions_api(
            db=db,
            days_ahead=days_ahead,
            store_id=store_id,
            safety_margin=safety_margin
        )
        
        logger.info(f"   ✅ {result['summary']['total_suggestions']} suggestions")
        
        return result
        
    except Exception as e:
        logger.exception(f"❌ Erreur suggestions achats : {e}")
        raise HTTPException(status_code=500, detail=str(e))

