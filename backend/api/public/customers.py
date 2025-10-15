#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
👤 API Publique : Clients (Espace e-commerce Délice’Go)
------------------------------------------------------------
Permet aux clients de :
 - Créer un compte (inscription)
 - Consulter leur profil
 - Mettre à jour leurs informations de base

🎯 Endpoints :
   POST /api/public/customers/           → Créer un client
   GET  /api/public/customers/{id}       → Profil client
   PUT  /api/public/customers/{id}       → Mise à jour
============================================================
"""

from __future__ import annotations
from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional

from backend.db import get_db
from backend.models import Customer

router = APIRouter(prefix="/api/public/customers", tags=["customers"])

# ============================================================
# 🧩 ROUTE : Création d’un client
# ============================================================

@router.post("/", summary="Créer un nouveau client")
def register_customer(
    first_name: str = Body(..., embed=True, description="Prénom du client"),
    last_name: str = Body(..., embed=True, description="Nom du client"),
    email: str = Body(..., embed=True, description="Adresse e-mail unique du client"),
    phone: Optional[str] = Body(None, embed=True, description="Numéro de téléphone du client"),
    db: Session = Depends(get_db),
):
    """
    ✳️ Crée un compte client minimal à partir des informations fournies.
    Si un client avec le même email existe déjà → erreur 400.
    """
    email = email.strip().lower()

    existing = db.query(Customer).filter(func.lower(Customer.email) == email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Un client avec cet e-mail existe déjà.")

    customer = Customer(
        first_name=first_name.strip(),
        last_name=last_name.strip(),
        email=email,
        phone=phone.strip() if phone else None,
        is_active=True,
    )

    db.add(customer)
    db.commit()
    db.refresh(customer)

    return {
        "status": "ok",
        "message": "Compte client créé avec succès.",
        "customer": customer.as_dict() if hasattr(customer, "as_dict") else {
            "id": customer.id,
            "first_name": customer.first_name,
            "last_name": customer.last_name,
            "email": customer.email,
        },
    }


# ============================================================
# 👁️ ROUTE : Récupération du profil client
# ============================================================

@router.get("/{customer_id}", summary="Récupérer le profil d’un client")
def get_customer(customer_id: int, db: Session = Depends(get_db)):
    """
    🔍 Retourne les informations de base d’un client via son identifiant.
    """
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Client introuvable.")
    return customer.as_dict() if hasattr(customer, "as_dict") else {
        "id": customer.id,
        "first_name": customer.first_name,
        "last_name": customer.last_name,
        "email": customer.email,
    }


# ============================================================
# ✏️ ROUTE : Mise à jour des informations client
# ============================================================

@router.put("/{customer_id}", summary="Mettre à jour les informations d’un client")
def update_customer(
    customer_id: int,
    first_name: Optional[str] = Body(None, embed=True),
    last_name: Optional[str] = Body(None, embed=True),
    phone: Optional[str] = Body(None, embed=True),
    db: Session = Depends(get_db),
):
    """
    ✏️ Met à jour certaines informations du client (prénom, nom, téléphone).
    """
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Client introuvable.")

    if first_name:
        customer.first_name = first_name.strip()
    if last_name:
        customer.last_name = last_name.strip()
    if phone:
        customer.phone = phone.strip()

    db.commit()
    db.refresh(customer)

    return {
        "status": "ok",
        "message": "Profil client mis à jour avec succès.",
        "customer": customer.as_dict() if hasattr(customer, "as_dict") else {
            "id": customer.id,
            "first_name": customer.first_name,
            "last_name": customer.last_name,
            "email": customer.email,
        },
    }
