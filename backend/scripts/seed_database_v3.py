#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🌱 Script : seed_database_v3.py (version stable finale)
------------------------------------------------------------
Repopule la base MySQL avec des données cohérentes pour
le projet Inpulse-AI Clone / Délice’Go.

⚙️ Fonctionnalités :
- Idempotent (pas de doublons)
- Peuplement complet : magasins, clients, produits, ventes,
  recettes, fournisseurs, météo, prévisions
- Option --verbose : affichage détaillé
- Option --reset : exécute reset_database.py avant le seed
============================================================
"""

import os
import sys
import subprocess
from datetime import datetime, timedelta
from dotenv import load_dotenv
from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

# === Imports locaux ===
from backend.db import engine
from backend.models import (
    Store, Supplier, Ingredient, MenuItem, Recipe, RecipeIngredient,
    Customer, Order, OrderItem, Sale, SalesForecast, ForecastDetail,
    WeatherData
)

# ============================================================
# ⚙️ Préparation
# ============================================================
load_dotenv()
session = Session(engine)
VERBOSE = "--verbose" in sys.argv
RESET_DB = "--reset" in sys.argv


def log(msg, emoji="🔹"):
    """Affiche un message stylisé."""
    print(f"{emoji} {msg}")


def upsert(model, data, unique_field="name"):
    """Insère ou met à jour un enregistrement sans doublons."""
    instance = session.execute(
        select(model).where(getattr(model, unique_field) == data[unique_field])
    ).scalar_one_or_none()

    if instance:
        for k, v in data.items():
            setattr(instance, k, v)
        action = "🌀 update"
    else:
        instance = model(**data)
        session.add(instance)
        action = "✨ insert"

    if VERBOSE:
        log(f"{action} {model.__tablename__}: {data}", "🔍")
    return instance


# ============================================================
# 🧹 Option --reset : réinitialisation avant seed
# ============================================================
if RESET_DB:
    log("Réinitialisation complète de la base en cours...", "🧹")
    subprocess.run(
        ["python3", "backend/scripts/reset_database.py"],
        check=True
    )
    log("✅ Base réinitialisée avec succès !", "✅")

print("\n🌱 Démarrage du seed (v3)...")

try:
    # ============================================================
    # 🏪 STORES
    # ============================================================
    stores = [
        {"name": "DéliceGo Bergerac", "code": "STR001", "city": "Bergerac"},
        {"name": "DéliceGo Athis-Mons", "code": "STR002", "city": "Athis-Mons"},
    ]
    store_objs = [upsert(Store, s, "code") for s in stores]
    session.commit()
    log(f"{len(store_objs)} stores insérés/validés.", "🏪")

    # ============================================================
    # 👥 CUSTOMERS
    # ============================================================
    customers = [
        {"name": "Jean Dupont", "email": "jean.dupont@example.com"},
        {"name": "Marie Curie", "email": "marie.curie@example.com"},
    ]
    cust_objs = [upsert(Customer, c, "email") for c in customers]
    session.commit()
    log(f"{len(cust_objs)} clients insérés/validés.", "👥")

    # ============================================================
    # 🧂 INGREDIENTS & SUPPLIERS
    # ============================================================
    suppliers = [
        {"name": "SML Food Plastic"},
        {"name": "Metro France"},
    ]
    supplier_objs = [upsert(Supplier, s, "name") for s in suppliers]
    session.commit()

    ingredients = [
        {"name": "Riz Japonais", "unit": "kg"},
        {"name": "Saumon", "unit": "kg"},
        {"name": "Avocat", "unit": "kg"},
    ]
    ing_objs = [upsert(Ingredient, i, "name") for i in ingredients]
    session.commit()
    log(f"{len(ing_objs)} ingrédients insérés/validés.", "🥦")

    # ============================================================
    # 🍣 MENU ITEMS & RECIPES
    # ============================================================
    menu_items = [
        {"name": "Sushi Saumon", "ean": "1111"},
        {"name": "Poke Bowl Avocat", "ean": "2222"},
    ]
    menu_objs = [upsert(MenuItem, m, "ean") for m in menu_items]
    session.commit()

    recipes = [
        {"name": "Recette Sushi Saumon"},
        {"name": "Recette Poke Bowl"},
    ]
    rec_objs = [upsert(Recipe, r, "name") for r in recipes]
    session.commit()

    recipe_ingredients = [
        {"recipe_id": rec_objs[0].id, "ingredient_id": ing_objs[0].id, "quantity": 0.2},
        {"recipe_id": rec_objs[0].id, "ingredient_id": ing_objs[1].id, "quantity": 0.1},
        {"recipe_id": rec_objs[1].id, "ingredient_id": ing_objs[2].id, "quantity": 0.3},
    ]
    for ri in recipe_ingredients:
        existing = session.query(RecipeIngredient).filter_by(**ri).first()
        if not existing:
            session.add(RecipeIngredient(**ri))
            if VERBOSE:
                log(f"✨ insert recipe_ingredient: {ri}")
    session.commit()
    log("Recettes et ingrédients associés insérés.", "🍱")

    # ============================================================
    # 💰 ORDERS + SALES
    # ============================================================
    now = datetime.now()
    order = Order(store_id=store_objs[0].id, customer_id=cust_objs[0].id, total_amount=25.5)
    session.add(order)
    session.flush()
    if VERBOSE:
        log(f"🧾 Order created: id={order.id}, total={order.total_amount}")

    # --- Lignes de commande ---
    items = [
        OrderItem(order_id=order.id, menu_item_id=menu_objs[0].id, quantity=2, unit_price=12.75),
    ]
    session.add_all(items)
    session.flush()

    # --- Ventes associées ---
    sales = [
        Sale(
            order_id=order.id,
            store_id=store_objs[0].id,
            menu_item_id=menu_objs[0].id,
            quantity=2,
            total_price=25.5,
            sales_date=now.date(),  # ✅ correspond à Sale.sales_date
        )
    ]
    session.add_all(sales)
    session.commit()
    log("1 commande + 1 vente insérées.", "💳")

    # ============================================================
    # 🌤 WEATHER
    # ============================================================
    weather = WeatherData(
        date=now.date(),
        location="Bergerac",
        temperature=22.5,
        condition="sunny",
    )
    session.merge(weather)
    session.commit()
    log("Données météo insérées.", "🌤")

    # ============================================================
    # 📈 SALES FORECASTS (factices)
    # ============================================================
    forecast = SalesForecast(
        model_version="1.0",
        created_at=now,
        forecast_date=now.date() + timedelta(days=1),
        horizon_days=7,
        store_id=store_objs[0].id,
    )
    session.add(forecast)
    session.flush()

    forecast_detail = ForecastDetail(
    forecast_id=forecast.id,
    store_id=store_objs[0].id,
    menu_item_id=menu_objs[0].id,
    forecast_date=now.date() + timedelta(days=1),
    predicted_qty=28.0,
    predicted_revenue=350.0,  # facultatif : CA simulé
    )

    session.add(forecast_detail)
    session.commit()
    log("Prévisions de ventes insérées.", "📊")

    # ============================================================
    # 🏁 Fin
    # ============================================================
    log("Seed v3 terminé avec succès.", "✅")

except SQLAlchemyError as e:
    session.rollback()
    log(f"❌ Erreur SQLAlchemy : {e}", "🚨")
    raise
except Exception as e:
    session.rollback()
    log(f"❌ Erreur inattendue : {e}", "💥")
    raise
finally:
    session.close()
