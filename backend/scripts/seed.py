#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
Script : seed.py
------------------------------------------------------------
🌱 Peuple la base de données Inpulse-AI Clone avec :
    - Points de vente (Stores)
    - Fournisseurs (Suppliers)
    - Ingrédients & Recettes
    - Produits (MenuItems)
    - Commandes / ventes de test

⚙️ 100% idempotent (aucun doublon)
🧩 Compatible avec le modèle SQLAlchemy de DéliceGo / Inpulse-AI Clone
============================================================
"""

import os
import sys
from datetime import date, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import select
from dotenv import load_dotenv

# ============================================================
# 🔧 Chemins & environnement
# ============================================================
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))           # backend/scripts
BACKEND_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))     # backend
PROJECT_ROOT = os.path.abspath(os.path.join(BACKEND_DIR, ".."))   # racine projet

for path in (BACKEND_DIR, PROJECT_ROOT):
    if path not in sys.path:
        sys.path.insert(0, path)

dotenv_backend = os.path.join(BACKEND_DIR, ".env")
dotenv_root = os.path.join(PROJECT_ROOT, ".env")

if os.path.exists(dotenv_backend):
    load_dotenv(dotenv_backend)
elif os.path.exists(dotenv_root):
    load_dotenv(dotenv_root)

# ============================================================
# 📦 Imports backend
# ============================================================
from backend.db import SessionLocal  # noqa: E402
from backend.models import (          # noqa: E402
    Store,
    Supplier,
    Ingredient,
    Recipe,
    MenuItem,
    Order,
    Sale,
)

# ============================================================
# 🧩 Fonctions utilitaires
# ============================================================
def get_or_create(session: Session, model, defaults=None, **kwargs):
    """
    Crée un enregistrement s’il n’existe pas (idempotent).
    Retourne (instance, created: bool)
    """
    instance = session.scalar(select(model).filter_by(**kwargs))
    if instance:
        return instance, False

    params = dict(kwargs)
    if defaults:
        params.update(defaults)

    instance = model(**params)
    session.add(instance)
    session.commit()
    return instance, True


# ============================================================
# 🌍 1️⃣ Stores (points de vente)
# ============================================================
def seed_stores(session: Session):
    print("\n🏪 Seed des points de vente :")
    stores_data = [
        {
            "name": "DéliceGo Bergerac",
            "city": "Bergerac",
            "address": "12 Rue du Marché, 24100 Bergerac",
            "postal_code": "24100",
            "country": "France",
            "latitude": 44.8532,
            "longitude": 0.4841,
        },
        {
            "name": "DéliceGo Bordeaux",
            "city": "Bordeaux",
            "address": "25 Rue Sainte-Catherine, 33000 Bordeaux",
            "postal_code": "33000",
            "country": "France",
            "latitude": 44.8378,
            "longitude": -0.5792,
        },
        {
            "name": "DéliceGo Périgueux",
            "city": "Périgueux",
            "address": "8 Rue Limogeanne, 24000 Périgueux",
            "postal_code": "24000",
            "country": "France",
            "latitude": 45.1845,
            "longitude": 0.7218,
        },
        {
            "name": "DéliceGo Toulouse",
            "city": "Toulouse",
            "address": "15 Allée Jean Jaurès, 31000 Toulouse",
            "postal_code": "31000",
            "country": "France",
            "latitude": 43.6045,
            "longitude": 1.444,
        },
    ]

    for store_data in stores_data:
        store, created = get_or_create(session, Store, name=store_data["name"], defaults=store_data)
        if created:
            print(f"✅ Ajouté : {store.name}")
        else:
            print(f"↩️ Existant : {store.name}")


# ============================================================
# 🧑‍🍳 2️⃣ Fournisseurs
# ============================================================
def seed_suppliers(session: Session):
    print("\n📦 Seed des fournisseurs :")
    suppliers_data = [
        {"name": "SML Food Plastic", "contact_email": "contact@smlfood.com"},
        {"name": "Metro France", "contact_email": "commande@metro.fr"},
        {"name": "Transgourmet", "contact_email": "support@transgourmet.fr"},
    ]

    for data in suppliers_data:
        supplier, created = get_or_create(session, Supplier, name=data["name"], defaults=data)
        if created:
            print(f"✅ Ajouté : {supplier.name}")
        else:
            print(f"↩️ Existant : {supplier.name}")


# ============================================================
# 🧂 3️⃣ Ingrédients & Recettes
# ============================================================
def seed_ingredients_and_recipes(session: Session):
    print("\n🥕 Seed des ingrédients & recettes :")

    rice, _ = get_or_create(session, Ingredient, name="Riz Japonais", defaults={"cost": 1.5, "unit": "kg"})
    salmon, _ = get_or_create(session, Ingredient, name="Saumon frais", defaults={"cost": 12.0, "unit": "kg"})
    avocado, _ = get_or_create(session, Ingredient, name="Avocat", defaults={"cost": 2.5, "unit": "kg"})

    poke_recipe, created = get_or_create(
        session,
        Recipe,
        name="Poke Saumon",
        defaults={"description": "Poke bowl saumon-avocat", "created_at": date.today()},
    )

    if created:
        print("✅ Recette créée : Poke Saumon")
    else:
        print("↩️ Recette existante : Poke Saumon")


# ============================================================
# 🍱 4️⃣ Produits (Menu Items)
# ============================================================
def seed_menu_items(session: Session):
    print("\n🍣 Seed des produits (Menu Items) :")

    items = [
        {"name": "Poke Saumon", "price": 12.9, "category": "Poke"},
        {"name": "Sushi Box 10p", "price": 9.9, "category": "Sushi"},
        {"name": "Wok Poulet", "price": 10.5, "category": "Wok"},
        {"name": "Pâtes Thai Crevettes", "price": 11.9, "category": "Wok"},
    ]

    for data in items:
        item, created = get_or_create(session, MenuItem, name=data["name"], defaults=data)
        if created:
            print(f"✅ Produit ajouté : {item.name}")
        else:
            print(f"↩️ Produit existant : {item.name}")


# ============================================================
# 🧾 5️⃣ Commandes / Ventes de test
# ============================================================
def seed_orders_and_sales(session: Session):
    print("\n💰 Seed des ventes de test :")

    store = session.scalar(select(Store).limit(1))
    menu_item = session.scalar(select(MenuItem).limit(1))

    if not store or not menu_item:
        print("⚠️ Impossible de créer les ventes (store ou produit manquant).")
        return

    for i in range(7):
        sale_date = date.today() - timedelta(days=i)
        order_ref = f"CMD-{sale_date.strftime('%Y%m%d')}"

        order, _ = get_or_create(session, Order, reference=order_ref, defaults={"store_id": store.id})

        sale, created = get_or_create(
            session,
            Sale,
            order_id=order.id,
            menu_item_id=menu_item.id,
            date=sale_date,
            defaults={
                "quantity": 5 + i,
                "revenue": round((5 + i) * menu_item.price, 2),
                "store_id": store.id,
            },
        )

        if created:
            print(f"✅ Vente ajoutée pour le {sale_date}")
        else:
            print(f"↩️ Vente déjà présente pour le {sale_date}")


# ============================================================
# 🚀 MAIN
# ============================================================
def main():
    print("\n🚀 Lancement du seed global Inpulse-AI Clone")
    print("============================================================")

    session = SessionLocal()
    try:
        seed_stores(session)
        seed_suppliers(session)
        seed_ingredients_and_recipes(session)
        seed_menu_items(session)
        seed_orders_and_sales(session)

        print("------------------------------------------------------------")
        print("🎯 Seed complet terminé avec succès ✅")
        print("============================================================\n")

    except Exception as e:
        session.rollback()
        print(f"💥 Erreur durant le seed : {e}")

    finally:
        session.close()
        print("🧹 Session SQLAlchemy fermée proprement.\n")


# ============================================================
# 🧪 CLI
# ============================================================
if __name__ == "__main__":
    main()
