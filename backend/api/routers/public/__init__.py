# -*- coding: utf-8 -*-
"""
============================================================
🌐 API Publique - Délice’Go / Inpulse-AI Clone
------------------------------------------------------------
Expose les endpoints REST ouverts aux clients :
 - Consultation du menu
 - Créneaux de livraison disponibles
 - Commande en ligne (création / suivi)
============================================================
"""

from fastapi import APIRouter

router = APIRouter(prefix="/public", tags=["public"])

from backend.api.routers.public import (
    customers_public,
    menu_public,
    orders_public,
    delivery_public,
)

router.include_router(customers_public.router)
router.include_router(menu_public.router)
router.include_router(orders_public.router)
router.include_router(delivery_public.router)
