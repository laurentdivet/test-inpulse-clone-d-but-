#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
👤 Router : user.py (v1.1-stable)
------------------------------------------------------------
Routes internes de gestion des utilisateurs (placeholder)
============================================================
"""

from fastapi import APIRouter

# Création du routeur FastAPI
router = APIRouter(prefix="/users", tags=["users"])

@router.get("/")
async def list_users():
    """
    Retourne une liste fictive d’utilisateurs.
    Sert juste à vérifier que le routeur fonctionne.
    """
    return {
        "status": "ok",
        "users": ["admin", "demo", "test"]
    }
