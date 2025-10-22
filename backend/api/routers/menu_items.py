#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🍣 API : Menu Items (CRUD Admin – Délice’Go v2.0 Stable ✅)
------------------------------------------------------------
Endpoints :
 - GET  /api/menu-items/                       → Liste
 - GET  /api/menu-items/{id}                   → Détail
 - GET  /api/menu-items/category/{cat}         → Filtre catégorie
 - POST /api/menu-items/                       → Créer
 - PUT  /api/menu-items/{id}                   → Mettre à jour
 - DELETE /api/menu-items/{id}                 → Supprimer
============================================================
"""

from typing import Optional, List
from fastapi import APIRouter, HTTPException, Depends, Query
from pydantic import BaseModel, Field, validator
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from backend.db import get_db
from backend.models.menu_item import MenuItem

router = APIRouter(prefix="/api/menu-items", tags=["menu"])

# ============================================================
# 🧩 Schémas Pydantic
# ============================================================
class MenuItemBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=255)
    category: str = Field(..., min_length=2, max_length=100)
    selling_price: float = Field(..., gt=0)
    ean: Optional[str] = Field(None, max_length=32)

    @validator("name", "category")
    def strip_text(cls, v: str) -> str:
        return v.strip()

class MenuItemCreate(MenuItemBase):
    pass

class MenuItemUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=255)
    category: Optional[str] = Field(None, min_length=2, max_length=100)
    selling_price: Optional[float] = Field(None, gt=0)
    ean: Optional[str] = Field(None, max_length=32)

    @validator("name", "category", pre=True, always=True)
    def strip_optional(cls, v):
        return v.strip() if isinstance(v, str) else v

class MenuItemOut(MenuItemBase):
    id: int

    class Config:
        from_attributes = True  # SQLAlchemy → Pydantic v2


# ============================================================
# 🔹 GET /api/menu-items
# ============================================================
@router.get("/", response_model=List[MenuItemOut])
def list_menu_items(
    q: Optional[str] = Query(None, description="Filtre texte (name/category)"),
    db: Session = Depends(get_db),
):
    query = db.query(MenuItem)
    if q:
        like = f"%{q}%"
        query = query.filter((MenuItem.name.ilike(like)) | (MenuItem.category.ilike(like)))
    items = query.order_by(MenuItem.name.asc()).all()
    return items


# ============================================================
# 🔹 GET /api/menu-items/{id}
# ============================================================
@router.get("/{item_id}", response_model=MenuItemOut)
def get_menu_item(item_id: int, db: Session = Depends(get_db)):
    item = db.query(MenuItem).filter(MenuItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Plat introuvable")
    return item


# ============================================================
# 🔹 GET /api/menu-items/category/{category}
# ============================================================
@router.get("/category/{category}", response_model=List[MenuItemOut])
def list_menu_items_by_category(category: str, db: Session = Depends(get_db)):
    items = (
        db.query(MenuItem)
        .filter(MenuItem.category.ilike(f"%{category}%"))
        .order_by(MenuItem.name.asc())
        .all()
    )
    if not items:
        raise HTTPException(status_code=404, detail=f"Aucun plat pour la catégorie '{category}'")
    return items


# ============================================================
# 🟢 POST /api/menu-items
# ============================================================
@router.post("/", response_model=MenuItemOut, status_code=201)
def create_menu_item(payload: MenuItemCreate, db: Session = Depends(get_db)):
    item = MenuItem(
        name=payload.name,
        category=payload.category,
        selling_price=payload.selling_price,
        ean=payload.ean,
    )
    db.add(item)
    try:
        db.commit()
        db.refresh(item)
    except IntegrityError as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=f"Contrainte violée: {e.orig}")
    return item


# ============================================================
# 🟡 PUT /api/menu-items/{id}
# ============================================================
@router.put("/{item_id}", response_model=MenuItemOut)
def update_menu_item(item_id: int, payload: MenuItemUpdate, db: Session = Depends(get_db)):
    item = db.query(MenuItem).filter(MenuItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Plat introuvable")

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(item, field, value)

    try:
        db.commit()
        db.refresh(item)
    except IntegrityError as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=f"Contrainte violée: {e.orig}")
    return item


# ============================================================
# 🔴 DELETE /api/menu-items/{id}
# ============================================================
@router.delete("/{item_id}", status_code=204)
def delete_menu_item(item_id: int, db: Session = Depends(get_db)):
    item = db.query(MenuItem).filter(MenuItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Plat introuvable")

    db.delete(item)
    db.commit()
    return None  # 204 No Content
