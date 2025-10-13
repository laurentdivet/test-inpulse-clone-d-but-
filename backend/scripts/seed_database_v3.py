#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🌱 Script : seed_database_v3.py (version stable finale)
------------------------------------------------------------
Repopule la base MySQL avec des données cohérentes pour
le projet Inpulse-AI Clone / Délice’Go.

⚙️ Options CLI :
  --verbose     → affiche les détails du processus
  --reset       → réinitialise la base avant le seed
  --ratio X     → définit le ratio coût/vente (ex: 0.65)
  --dry-run     → simule sans rien insérer ni modifier
  --no-forecast → ne génère pas les prévisions météo/ventes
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
    Customer, Order, OrderItem, Sale, SalesForecast, ForecastDetail, WeatherData
)

# ============================================================
# ⚙️ Préparation des options CLI
# ============================================================
load_dotenv()
session = Session(bind=engine)

VERBOSE = "--verbose" in sys.argv
RESET_DB = "--reset" in sys.argv
DRY_RUN = "--dry-run" in sys.argv
NO_FORECAST = "--no-forecast" in sys.argv

RATIO = 0.7
if "--ratio" in sys.argv:
    try:
        idx = sys.argv.index("--ratio") + 1
        RATIO = float(sys.argv[idx])
    except (IndexError, ValueError):
        print("⚠️  Utilisation invalide de --ratio (ex: --ratio 0.65). Ratio par défaut = 0.7")

def log(msg, emoji="🔹"):
    if VERBOSE:
        print(f"{emoji} {msg}")

# ============================================================
# 🧹 Option --reset : réinitialisation avant seed
# ============================================================
if RESET_DB:
    print("🧹 Réinitialisation complète de la base en cours...")
    subprocess.run(["python3", "backend/scripts/reset_database.py"], check=True)
    print("✅ Base réinitialisée avec succès !")

print(f"\n🌱 Démarrage du seed (v3, ratio={RATIO}, dry_run={DRY_RUN}, forecast={'OFF' if NO_FORECAST else 'ON'})...\n")

try:
    if not DRY_RUN:
        # ============================================================
        # 🏪 STORES
        # ============================================================
        stores = [
            {"name": "DéliceGo Bergerac", "code": "STR001", "city": "Bergerac"},
            {"name": "DéliceGo Athis-Mons", "code": "STR002", "city": "Athis-Mons"},
        ]
        store_objs = [session.merge(Store(**s)) for s in stores]
        session.commit()
        log(f"{len(store_objs)} stores insérés/validés.", "🏪")

        # ============================================================
        # 👥 CUSTOMERS
        # ============================================================
        customers = [
            {"name": "Jean Dupont", "email": "jean.dupont@example.com"},
            {"name": "Marie Curie", "email": "marie.curie@example.com"},
        ]
        for c in customers:
            session.merge(Customer(**c))
        session.commit()
        log("Clients insérés/validés.", "👥")

        # ============================================================
        # 🧂 INGREDIENTS + SUPPLIERS
        # ============================================================
        suppliers = [{"name": "SML Food Plastic"}, {"name": "Metro France"}]
        for s in suppliers:
            session.merge(Supplier(**s))
        session.commit()

        ingredients = [
            {"name": "Riz Japonais", "unit": "kg"},
            {"name": "Saumon", "unit": "kg"},
            {"name": "Avocat", "unit": "kg"},
        ]
        for i in ingredients:
            session.merge(Ingredient(**i))
        session.commit()
        log("Ingrédients et fournisseurs insérés.", "🥦")

        # ============================================================
        # 🍣 MENU ITEMS
        # ============================================================
        default_supplier = session.query(Supplier).first()
        menu_items = [
            {"name": "Sushi Saumon", "ean": "1111", "category": "Plats préparés", "selling_price": 12.75, "supplier_id": default_supplier.id},
            {"name": "Poke Bowl Avocat", "ean": "2222", "category": "Plats préparés", "selling_price": 12.50, "supplier_id": default_supplier.id},
            {"name": "Sushi Mix", "ean": "3333", "category": "Plats préparés", "selling_price": 10.90, "supplier_id": default_supplier.id},
            {"name": "Pizza Burrata", "ean": "4444", "category": "Plats préparés", "selling_price": 11.10, "supplier_id": default_supplier.id},
        ]
        for m in menu_items:
            session.merge(MenuItem(**m))
        session.commit()
        log("Menu items insérés.", "🍣")

        # ============================================================
        # 💰 ORDERS + SALES
        # ============================================================
        now = datetime.now()
        store = session.query(Store).first()
        customer = session.query(Customer).first()
        sushi = session.query(MenuItem).filter_by(name="Sushi Saumon").first()

        order = Order(store_id=store.id, customer_id=customer.id, total_amount=25.5)
        session.add(order)
        session.flush()

        sale = Sale(
            store_id=store.id,
            order_id=order.id,
            menu_item_id=sushi.id,
            quantity=2,
            unit_price=sushi.selling_price,
            total_price=sushi.selling_price * 2,
            sales_date=now.date(),
        )
        session.add(sale)
        session.commit()
        log("1 commande + 1 vente insérées.", "💳")

    # ============================================================
    # 💰 Post-traitement : mise à jour des coûts
    # ============================================================
    from backend.scripts.update_costs import main as update_costs_main
    print("\n💰 Mise à jour automatique des coûts (cost_price, total_cost)...")
    update_costs_main(ratio=RATIO, dry_run=DRY_RUN)
    print("✅ Coûts mis à jour avec succès.")

    # ============================================================
    # 🌤 WEATHER & FORECASTS (optionnel)
    # ============================================================
    if not NO_FORECAST:
        now = datetime.now()
        weather = WeatherData(date=now.date(), location="Bergerac", temperature=22.5, condition="sunny")
        session.merge(weather)
        session.commit()
        log("Données météo insérées.", "🌤")

        forecast = SalesForecast(
            model_version="1.0",
            created_at=now,
            forecast_date=now.date() + timedelta(days=1),
            horizon_days=7,
            store_id=1,
        )
        session.add(forecast)
        session.flush()

        forecast_detail = ForecastDetail(
            forecast_id=forecast.id,
            store_id=1,
            menu_item_id=1,
            forecast_date=now.date() + timedelta(days=1),
            predicted_qty=28.0,
            predicted_revenue=350.0,
        )
        session.add(forecast_detail)
        session.commit()
        log("Prévisions de ventes insérées.", "📊")
    else:
        log("⏭️  Prévisions et météo ignorées (--no-forecast).")

    print("\n✅ Seed v3 exécuté avec succès.")

except SQLAlchemyError as e:
    session.rollback()
    print(f"❌ Erreur SQLAlchemy : {e}")
except Exception as e:
    session.rollback()
    print(f"💥 Erreur inattendue : {e}")
finally:
    session.close()
