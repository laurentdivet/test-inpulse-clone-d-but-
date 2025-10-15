#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🍱 API Publique : Menu / Catalogue Produits Délice’Go
------------------------------------------------------------
Expose la liste des produits disponibles à la vente côté client :
 - Catalogue complet ou filtré (catégorie, recherche)
 - Détails d’un produit (par ID)
 - Pagination & tri par nom

🎯 Endpoints :
   GET  /api/public/menu/                   → liste complète (avec filtres)
   GET  /api/public/menu/{menu_id}          → détail d’un produit
============================================================
"""

from __future__ import annotations
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from backend.db import get_db
from backend.models import MenuItem

# ============================================================
# 🚀 Initialisation du routeur
# ============================================================
router = APIRouter(
    prefix="/api/public/menu",
    tags=["menu"],
    responses={404: {"description": "Produit non trouvé"}},
)

# ============================================================
# 📦 ROUTES PUBLIQUES - MENU CATALOGUE
# ============================================================

@router.get("/", summary="Liste des produits vendables", response_description="Liste paginée des produits actifs")
def list_menu_items(
    db: Session = Depends(get_db),
    category: str | None = Query(None, description="Filtrer par catégorie (ex: Japonais, Italien...)"),
    search: str | None = Query(None, description="Recherche texte sur le nom du produit"),
    page: int = Query(1, ge=1, description="Numéro de page (défaut: 1)"),
    limit: int = Query(20, ge=1, le=100, description="Nombre d’éléments par page (max: 100)"),
):
    """
    🔍 Retourne la liste des produits actifs (`is_active=True`) disponibles à la vente.
    Permet de filtrer par catégorie ou par mot-clé (`search`).
    Supporte pagination simple via `page` et `limit`.
    """
    query = db.query(MenuItem).filter(MenuItem.is_active == True)

    # Filtres dynamiques
    if category:
        query = query.filter(MenuItem.category.ilike(f"%{category.strip()}%"))
    if search:
        query = query.filter(MenuItem.name.ilike(f"%{search.strip()}%"))

    # Pagination
    total = db.query(func.count(MenuItem.id)).filter(MenuItem.is_active == True).scalar()
    offset = (page - 1) * limit
    items = (
        query.order_by(MenuItem.name.asc())
        .offset(offset)
        .limit(limit)
        .all()
    )

    return {
        "page": page,
        "limit": limit,
        "total": total,
        "count": len(items),
        "items": [i.as_dict() for i in items],
    }


@router.get("/{menu_id}", summary="Détail d’un produit", response_description="Informations complètes sur un produit")
def get_menu_item(menu_id: int, db: Session = Depends(get_db)):
    """
    🔎 Retourne le détail complet d’un produit du menu actif.
    Utilisé côté frontend pour l’affichage individuel.
    """
    item = (
        db.query(MenuItem)
        .filter(MenuItem.id == menu_id, MenuItem.is_active == True)
        .first()
    )

    if not item:
        raise HTTPException(status_code=404, detail="Produit introuvable ou inactif.")

    return item.as_dict()
