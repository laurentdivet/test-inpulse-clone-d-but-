#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🚚 API Publique : Créneaux de livraison (Délice’Go)
------------------------------------------------------------
Expose les créneaux disponibles pour la commande client.
 - Liste des créneaux actifs pour une date donnée
 - Filtrage par jour (aujourd’hui par défaut)
 - Résultat prêt à consommer côté frontend

🎯 Endpoints :
   GET /api/public/delivery_slots/             → Créneaux du jour
   GET /api/public/delivery_slots?date=YYYY-MM-DD → Créneaux pour une date donnée
============================================================
"""

from __future__ import annotations
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from datetime import date, datetime
from typing import Optional

from backend.db import get_db
from backend.models import DeliverySlot

router = APIRouter(prefix="/api/public/delivery_slots", tags=["delivery_slots"])

# ============================================================
# 📦 ROUTE : Liste des créneaux disponibles
# ============================================================

@router.get("/", summary="Lister les créneaux de livraison disponibles")
def list_delivery_slots(
    db: Session = Depends(get_db),
    target_date: Optional[date] = Query(
        None,
        description="Date cible au format YYYY-MM-DD (défaut : aujourd’hui)",
    ),
):
    """
    🔍 Retourne la liste des créneaux de livraison disponibles pour une date donnée.

    Exemple :
    ```
    GET /api/public/delivery_slots?date=2025-10-16
    ```
    """
    target_date = target_date or date.today()

    slots = (
        db.query(DeliverySlot)
        .filter(
            DeliverySlot.date == target_date,
            DeliverySlot.available == True,
        )
        .order_by(DeliverySlot.start_time.asc())
        .all()
    )

    return {
        "date": target_date.isoformat(),
        "count": len(slots),
        "slots": [
            {
                "id": s.id,
                "date": s.date.isoformat(),
                "start_time": s.start_time.strftime("%H:%M") if s.start_time else None,
                "end_time": s.end_time.strftime("%H:%M") if s.end_time else None,
                "capacity": s.capacity,
                "available": bool(s.available),
                "store_id": s.store_id,
            }
            for s in slots
        ],
    }
