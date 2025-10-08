#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
Script : seed.py
------------------------------------------------------------
🌱 Peuple la base de données Inpulse-AI Clone avec :
    - Points de vente (Stores)
    - Fournisseurs (Suppliers)
    - Ingrédients & Recettes (si modèles présents)
    - Produits (MenuItems)
    - Commandes / Ventes de test (avec ou sans Order)

⚙️ 100% idempotent (aucun doublon)
🧩 Compatible avec le modèle SQLAlchemy de DéliceGo / Inpulse-AI Clone
    + tolérant aux variations de champs (selling_price/price, sale_date/date, etc.)
============================================================
"""

import os
import sys
from datetime import date, timedelta
from typing import Optional, Tuple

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
# 📦 Imports backend (tolérants selon présence des modèles)
# ============================================================
try:
    from backend.db import SessionLocal
except Exception as e:
    print(f"❌ Impossible d'importer backend.db : {e}")
    print("💡 Lance depuis la racine avec PYTHONPATH=. ")
    sys.exit(1)

# Modèles indispensables
try:
    from backend.models import Store, Supplier, MenuItem, Sale
except Exception as e:
    print(f"❌ Modèles indispensables manquants (Store/Supplier/MenuItem/Sale) : {e}")
    sys.exit(1)

# Modèles optionnels
try:
    from backend.models import Recipe  # optionnel
    HAS_RECIPE = True
except Exception:
    Recipe = None
    HAS_RECIPE = False

try:
    from backend.models import Ingredient  # optionnel
    HAS_INGREDIENT = True
except Exception:
    Ingredient = None
    HAS_INGREDIENT = False

try:
    from backend.models import Order  # optionnel
    HAS_ORDER = True
except Exception:
    Order = None
    HAS_ORDER = False


# ============================================================
# 🧩 Utils idempotents et helpers schéma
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


def set_menuitem_price_defaults(data: dict) -> dict:
    """
    Normalise la clé de prix selon le modèle MenuItem :
    - préfère 'selling_price' si l'attribut existe sur le modèle
    - sinon utilise 'price'
    """
    norm = data.copy()
    intended_price = data.get("price") or data.get("selling_price")
    if intended_price is None:
        return norm

    if hasattr(MenuItem, "selling_price"):
        norm["selling_price"] = intended_price
        norm.pop("price", None)
    else:
        norm["price"] = intended_price
        norm.pop("selling_price", None)
    return norm


def sale_field_names() -> Tuple[str, str, str, str]:
    """
    Retourne (date_field, qty_field, amount_field, store_field) pour le modèle Sale.
    - gère variations: sale_date/date, quantity/qty, revenue/total_amount/amount, store_id
    """
    date_field = "sale_date" if hasattr(Sale, "sale_date") else ("date" if hasattr(Sale, "date") else "sale_date")
    qty_field = "quantity" if hasattr(Sale, "quantity") else ("qty" if hasattr(Sale, "qty") else "quantity")
    amount_field = (
        "revenue" if hasattr(Sale, "revenue")
        else ("total_amount" if hasattr(Sale, "total_amount") else ("amount" if hasattr(Sale, "amount") else "revenue"))
    )
    store_field = "store_id" if hasattr(Sale, "store_id") else ("store" if hasattr(Sale, "store") else "store_id")
    return date_field, qty_field, amount_field, store_field


def order_field_names() -> Tuple[str]:
    """
    Retourne (reference_field,) pour Order si existant, sinon ('reference',)
    """
    if not HAS_ORDER:
        return ("reference",)
    ref_field = "reference" if hasattr(Order, "reference") else "code"
    return (ref_field,)


# ============================================================
# 🌍 1️⃣ Stores (points de vente)
# ============================================================
def seed_stores(session: Session):
    print("\n🏪 Seed des points de vente :")
    stores_data = [
        {
            "name": "DéliceGo Bergerac",
            "city": "Bergerac",
            "address": "12 Rue du Marché",
            "postal_code": "24100",
            "country": "France",
            "latitude": 44.8532,
            "longitude": 0.4841,
        },
        {
            "name": "DéliceGo Bordeaux",
            "city": "Bordeaux",
            "address": "25 Rue Sainte-Catherine",
            "postal_code": "33000",
            "country": "France",
            "latitude": 44.8378,
            "longitude": -0.5792,
        },
        {
            "name": "DéliceGo Périgueux",
            "city": "Périgueux",
            "address": "8 Rue Limogeanne",
            "postal_code": "24000",
            "country": "France",
            "latitude": 45.1845,
            "longitude": 0.7218,
        },
        {
            "name": "DéliceGo Toulouse",
            "city": "Toulouse",
            "address": "15 Allée Jean Jaurès",
            "postal_code": "31000",
            "country": "France",
            "latitude": 43.6045,
            "longitude": 1.4440,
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
# 🧂 3️⃣ Ingrédients & Recettes (optionnels)
# ============================================================
def seed_ingredients_and_recipes(session: Session):
    print("\n🥕 Seed des ingrédients & recettes :")

    if not HAS_RECIPE and not HAS_INGREDIENT:
        print("ℹ️ Modèles Recipe/Ingredient non présents — étape ignorée.")
        return

    if HAS_INGREDIENT:
        rice, _ = get_or_create(session, Ingredient, name="Riz Japonais", defaults={"cost": 1.5, "unit": "kg"})
        salmon, _ = get_or_create(session, Ingredient, name="Saumon frais", defaults={"cost": 12.0, "unit": "kg"})
        avocado, _ = get_or_create(session, Ingredient, name="Avocat", defaults={"cost": 2.5, "unit": "kg"})
        _ = (rice, salmon, avocado)  # éviter warnings
    else:
        print("ℹ️ Ingredient non disponible — on crée la recette sans liens d’ingrédients.")

    if HAS_RECIPE:
        poke_recipe, created = get_or_create(
            session,
            Recipe,
            name="Poke Saumon",
            defaults={"description": "Poke bowl saumon-avocat", "created_at": date.today()},
        )
        print("✅ Recette créée : Poke Saumon" if created else "↩️ Recette existante : Poke Saumon")


# ============================================================
# 🍱 4️⃣ Produits (Menu Items)
# ============================================================
def seed_menu_items(session: Session):
    print("\n🍣 Seed des produits (Menu Items) :")

    # Définition “générique” → conversion automatique selling_price/price
    items = [
        {"name": "Poke Saumon", "price": 12.9, "category": "Poke"},
        {"name": "Sushi Box 10p", "price": 9.9, "category": "Sushi"},
        {"name": "Wok Poulet", "price": 10.5, "category": "Wok"},
        {"name": "Pâtes Thai Crevettes", "price": 11.9, "category": "Wok"},
    ]

    for data in items:
        defaults = set_menuitem_price_defaults(data)
        item, created = get_or_create(session, MenuItem, name=defaults["name"], defaults=defaults)
        if created:
            print(f"✅ Produit ajouté : {item.name}")
        else:
            print(f"↩️ Produit existant : {item.name}")


# ============================================================
# 🧾 5️⃣ Commandes / Ventes de test
# ============================================================
def seed_orders_and_sales(session: Session):
    print("\n💰 Seed des ventes de test :")

    store = session.scalar(select(Store).order_by(Store.id.asc()))
    menu_item = session.scalar(select(MenuItem).order_by(MenuItem.id.asc()))

    if not store or not menu_item:
        print("⚠️ Impossible de créer les ventes (store ou produit manquant).")
        return

    # Déterminer les noms de champs réels sur Sale
    date_field, qty_field, amount_field, store_field = sale_field_names()

    # Si Order est disponible, on prépare la clé de référence
    if HAS_ORDER:
        (ref_field,) = order_field_names()

    # Trouver le prix du produit (selling_price ou price)
    unit_price = None
    if hasattr(menu_item, "selling_price"):
        unit_price = float(menu_item.selling_price)
    elif hasattr(menu_item, "price"):
        unit_price = float(menu_item.price)
    else:
        unit_price = 10.0  # fallback

    for i in range(7):
        d = date.today() - timedelta(days=i)
        order_ref = f"CMD-{d.strftime('%Y%m%d')}"

        order_id = None
        if HAS_ORDER:
            order_defaults = {"store_id": store.id}
            order, _ = get_or_create(session, Order, **{ref_field: order_ref}, defaults=order_defaults)
            order_id = order.id

        qty = 5 + i
        total_amount = round(qty * unit_price, 2)

        sale_kwargs = {
            "menu_item_id": menu_item.id,
        }
        sale_defaults = {
            qty_field: qty,
            amount_field: total_amount,
            store_field: store.id,
        }

        # Clé de date
        sale_kwargs[date_field] = d
        # Lier la commande si possible
        if HAS_ORDER and hasattr(Sale, "order_id"):
            sale_kwargs["order_id"] = order_id

        sale, created = get_or_create(session, Sale, defaults=sale_defaults, **sale_kwargs)
        if created:
            print(f"✅ Vente ajoutée pour le {d.isoformat()} ({qty} u, {total_amount} €)")
        else:
            print(f"↩️ Vente déjà présente pour le {d.isoformat()}")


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
        seed_ingredients_and_recipes(session)  # ignorée si modèles absents
        seed_menu_items(session)
        seed_orders_and_sales(session)

        print("------------------------------------------------------------")
        print("🎯 Seed complet terminé avec succès ✅")
        print(f"🗂️  Stores en base    : {session.query(Store).count()}")
        print(f"🧾  Produits en base  : {session.query(MenuItem).count()}")
        print("============================================================\n")

    except Exception as e:
        session.rollback()
        print(f"💥 Erreur durant le seed : {e}")
        raise
    finally:
        session.close()
        print("🧹 Session SQLAlchemy fermée proprement.\n")


# ============================================================
# 🧪 CLI
# ============================================================
if __name__ == "__main__":
    main()
