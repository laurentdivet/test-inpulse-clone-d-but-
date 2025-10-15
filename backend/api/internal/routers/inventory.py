#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🧾 Module : backend/api/internal/routers/inventory.py
------------------------------------------------------------
Gestion complète des inventaires Délice’Go :
 - Laboratoire → inventorie les ingrédients (matières premières)
 - Magasins    → inventorient les menus finis
 - Prend en compte les mouvements, valorisations et remises à jour

⚙️ Routes principales :
   GET  /api/internal/inventory/              → liste globale
   GET  /api/internal/inventory/{store_id}    → inventaire d’un magasin ou labo
   POST /api/internal/inventory/update        → met à jour les quantités
   POST /api/internal/inventory/movement      → enregistre un mouvement (entrée/sortie)
============================================================
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

from backend.db import get_db
from backend.models import (
    InventoryItem,
    StockMovement,
    Store,
    MenuItem,
    Ingredient,
)

router = APIRouter(prefix="/api/internal/inventory", tags=["inventory"])

# ============================================================
# 🧩 SCHEMAS Pydantic
# ============================================================

class InventoryUpdate(BaseModel):
    """Payload pour la mise à jour directe d’un stock."""
    item_id: int
    quantity: float
    store_id: int
    updated_by: Optional[str] = "system"


class StockMovementCreate(BaseModel):
    """Payload pour enregistrer un mouvement de stock."""
    item_id: int
    store_id: int
    movement_type: str  # IN / OUT / ADJUSTMENT
    quantity: float
    comment: Optional[str] = None
    user: Optional[str] = "system"


# ============================================================
# 📦 ROUTES INVENTAIRE
# ============================================================

@router.get("/")
def list_all_inventory(db: Session = Depends(get_db)):
    """
    Retourne l’inventaire global (tous magasins + laboratoire).
    """
    items = (
        db.query(InventoryItem)
        .join(Store, Store.id == InventoryItem.store_id)
        .all()
    )
    return [
        {
            "id": i.id,
            "store": i.store.name if i.store else None,
            "reference_type": i.reference_type,
            "reference_name": i.reference_name,
            "quantity": i.quantity,
            "unit": i.unit,
            "last_updated": i.updated_at,
        }
        for i in items
    ]


@router.get("/{store_id}")
def list_inventory_by_store(store_id: int, db: Session = Depends(get_db)):
    """
    Retourne l’inventaire d’un magasin (menus finis)
    ou du laboratoire (ingrédients).
    """
    store = db.query(Store).filter(Store.id == store_id).first()
    if not store:
        raise HTTPException(status_code=404, detail="Magasin introuvable")

    items = (
        db.query(InventoryItem)
        .filter(InventoryItem.store_id == store_id)
        .order_by(InventoryItem.reference_name)
        .all()
    )

    return {
        "store": store.name,
        "type": "laboratoire" if "labo" in store.name.lower() else "magasin",
        "count": len(items),
        "items": [
            {
                "id": i.id,
                "reference": i.reference_name,
                "quantity": i.quantity,
                "unit": i.unit,
                "last_updated": i.updated_at,
            }
            for i in items
        ],
    }


@router.post("/update")
def update_inventory(payload: InventoryUpdate, db: Session = Depends(get_db)):
    """
    Met à jour la quantité d’un article dans un magasin ou au laboratoire.
    Crée l’entrée si elle n’existe pas encore.
    """
    item = (
        db.query(InventoryItem)
        .filter(
            InventoryItem.store_id == payload.store_id,
            InventoryItem.id == payload.item_id,
        )
        .first()
    )

    # --- Création si l’article n’existe pas encore ---
    if not item:
        ingredient = db.query(Ingredient).filter(Ingredient.id == payload.item_id).first()
        menu = db.query(MenuItem).filter(MenuItem.id == payload.item_id).first()

        ref_type = "ingredient" if ingredient else "menu_item"
        ref_name = ingredient.name if ingredient else (menu.name if menu else "Inconnu")

        item = InventoryItem(
            id=payload.item_id,
            store_id=payload.store_id,
            reference_type=ref_type,
            reference_name=ref_name,
            quantity=payload.quantity,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )
        db.add(item)
    else:
        item.quantity = payload.quantity
        item.updated_at = datetime.utcnow()

    # --- Ajout d’un mouvement d’ajustement ---
    movement = StockMovement(
        item_id=item.id,
        store_id=payload.store_id,
        movement_type="ADJUSTMENT",
        quantity=payload.quantity,
        comment=f"Ajustement manuel par {payload.updated_by}",
        created_at=datetime.utcnow(),
    )
    db.add(movement)
    db.commit()
    db.refresh(item)

    return {
        "status": "ok",
        "message": f"Inventaire mis à jour ({item.reference_name})",
        "item_id": item.id,
        "quantity": item.quantity,
    }


@router.post("/movement")
def record_movement(payload: StockMovementCreate, db: Session = Depends(get_db)):
    """
    Enregistre un mouvement de stock (entrée, sortie ou ajustement).
    Met automatiquement à jour la quantité du stock correspondant.
    """
    item = db.query(InventoryItem).filter(InventoryItem.id == payload.item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Article introuvable dans l’inventaire")

    if payload.movement_type not in {"IN", "OUT", "ADJUSTMENT"}:
        raise HTTPException(status_code=400, detail="Type de mouvement invalide")

    # --- Calcul de la nouvelle quantité ---
    if payload.movement_type == "IN":
        item.quantity += payload.quantity
    elif payload.movement_type == "OUT":
        item.quantity = max(0, item.quantity - payload.quantity)
    elif payload.movement_type == "ADJUSTMENT":
        # Pas de changement automatique : déjà géré côté update_inventory
        pass

    item.updated_at = datetime.utcnow()

    # --- Log du mouvement ---
    movement = StockMovement(
        item_id=payload.item_id,
        store_id=payload.store_id,
        movement_type=payload.movement_type,
        quantity=payload.quantity,
        comment=payload.comment or f"Mouvement {payload.movement_type} enregistré par {payload.user}",
        created_at=datetime.utcnow(),
    )

    db.add(movement)
    db.commit()
    db.refresh(item)

    return {
        "status": "ok",
        "message": f"Mouvement {payload.movement_type} enregistré",
        "item_id": item.id,
        "new_quantity": item.quantity,
    }
