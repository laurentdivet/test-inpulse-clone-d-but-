#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🍣 API : Menu Items (Délice’Go)
------------------------------------------------------------
Expose les plats disponibles (MenuItem) pour le frontend :
 - /api/menu-items → liste complète
 - /api/menu-items/{id} → détail d’un plat
============================================================
"""

from fastapi import APIRouter, HTTPException
from sqlalchemy.orm import Session
from backend.db import get_session
from backend.models.menu_item import MenuItem

router = APIRouter(prefix="/api/menu-items", tags=["menu"])

# ============================================================
# 🔹 GET /api/menu-items
# ============================================================
@router.get("/")
def list_menu_items():
    """Retourne la liste complète des plats disponibles."""
    with get_session() as session:
        items = session.query(MenuItem).all()
        return [
            {
                "id": i.id,
                "name": i.name,
                "category": i.category,
                "selling_price": i.selling_price,
                "ean": i.ean,
            }
            for i in items
        ]

# ============================================================
# 🔹 GET /api/menu-items/{id}
# ============================================================
@router.get("/{item_id}")
def get_menu_item(item_id: int):
    """Retourne le détail d’un plat par ID."""
    with get_session() as session:
        item = session.query(MenuItem).filter(MenuItem.id == item_id).first()
        if not item:
            raise HTTPException(status_code=404, detail="Plat introuvable")
        return {
            "id": item.id,
            "name": item.name,
            "category": item.category,
            "selling_price": item.selling_price,
            "ean": item.ean,
        }
