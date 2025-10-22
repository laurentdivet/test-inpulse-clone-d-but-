#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🌱 Script : seed_database_v3.py (version stable finale v11.0)
------------------------------------------------------------
Repopule la base MySQL avec des données cohérentes pour
le projet Inpulse-AI Clone / Délice’Go.

⚙️ Options CLI :
  --db-url URL  → URL SQLAlchemy (ex: mysql+pymysql://user:pass@127.0.0.1/inpulse_test)
  --verbose     → affiche les détails du processus
  --reset       → réinitialise la base avant le seed
  --ratio X     → définit le ratio coût/vente (ex: 0.65)
  --dry-run     → simule sans rien insérer ni modifier
  --no-forecast → ne génère pas les prévisions météo/ventes
============================================================
"""

from __future__ import annotations

import os
import sys
import subprocess
from datetime import datetime, timedelta
from typing import Optional

from dotenv import load_dotenv
from sqlalchemy import select, create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.exc import SQLAlchemyError

# ---------------------------------------------------------------------
# CLI parsing simple
# ---------------------------------------------------------------------
def _arg(flag: str) -> bool:
    return flag in sys.argv

def _arg_val(flag: str, default: Optional[str] = None) -> Optional[str]:
    if flag in sys.argv:
        try:
            return sys.argv[sys.argv.index(flag) + 1]
        except Exception:
            return default
    return default

# ============================================================
# ⚙️ Préparation des options CLI
# ============================================================
load_dotenv()

VERBOSE = _arg("--verbose")
RESET_DB = _arg("--reset")
DRY_RUN = _arg("--dry-run")
NO_FORECAST = _arg("--no-forecast")
DB_URL = _arg_val("--db-url", os.getenv("DATABASE_URL") or os.getenv("DB_URL"))

try:
    RATIO = float(_arg_val("--ratio", "0.70"))
except ValueError:
    print("⚠️  --ratio invalide, on utilisera 0.70")
    RATIO = 0.70

def vlog(msg: str, emoji: str = "🔹") -> None:
    if VERBOSE:
        print(f"{emoji} {msg}")

if not DB_URL:
    # Fallback : compose à partir des variables d'env
    DB_URL = (
        f"mysql+pymysql://{os.getenv('DB_USER','inpulse')}:{os.getenv('DB_PASSWORD','')}"
        f"@{os.getenv('DB_HOST','127.0.0.1')}:{os.getenv('DB_PORT','3306')}/{os.getenv('DB_NAME','inpulse')}"
    )

print(f"🔎 Cible DB URL : {DB_URL}")

# ============================================================
# 🗄️ Connexion DB
# ============================================================
engine = create_engine(DB_URL, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=True, autocommit=False, future=True)

# === Imports modèles APRÈS engine (évite certains side-effects) ===
from backend.models import (  # noqa: E402
    Store, Supplier, Ingredient, MenuItem, Recipe, RecipeIngredient,
    Customer, Order, OrderItem, Sale, SalesForecast, ForecastDetail, WeatherData,
)

# ============================================================
# 🧹 Option --reset : réinitialisation avant seed
# ============================================================
if RESET_DB:
    print("🧹 Réinitialisation complète de la base en cours...")
    # Ce script doit exister côté repo ; sinon on skip proprement
    try:
        subprocess.run(
            [sys.executable, "backend/scripts/reset_database.py", "--db-url", DB_URL],
            check=True,
        )
        print("✅ Base réinitialisée avec succès !")
    except Exception as e:
        print(f"⚠️ Impossible d'exécuter reset_database.py : {e} (on continue)")

print(f"\n🌱 Démarrage du seed v3 (ratio={RATIO:.2f}, dry_run={DRY_RUN}, forecast={'OFF' if NO_FORECAST else 'ON'})...\n")

# ============================================================
# 🔁 Helpers idempotents
# ============================================================
def get_or_create(session: Session, model, defaults: dict | None = None, **kwargs):
    """Idempotent : retourne une instance existante ou la crée."""
    stmt = select(model).filter_by(**kwargs)
    obj = session.execute(stmt).scalars().first()
    if obj:
        if defaults:
            # Mise à jour légère si besoin
            for k, v in defaults.items():
                setattr(obj, k, v if v is not None else getattr(obj, k))
        return obj, False
    if DRY_RUN:
        return model(**{**kwargs, **(defaults or {})}), True
    obj = model(**{**kwargs, **(defaults or {})})
    session.add(obj)
    session.flush()
    return obj, True

# ============================================================
# 🚀 Seed principal
# ============================================================
session: Session = SessionLocal()
try:
    if not DRY_RUN:
        # ----------------------------------------------------
        # 🏪 STORES
        # ----------------------------------------------------
        stores_seed = [
            {"name": "DéliceGo Bergerac", "code": "STR001", "city": "Bergerac"},
            {"name": "DéliceGo Athis-Mons", "code": "STR002", "city": "Athis-Mons"},
        ]
        for s in stores_seed:
            get_or_create(session, Store, **{"name": s["name"]}, defaults=s)
        session.commit()
        vlog("Stores OK", "🏪")

        # ----------------------------------------------------
        # 👥 CUSTOMERS (avec first_name / last_name non nuls)
        # ----------------------------------------------------
        customers_seed = [
            {"first_name": "Jean",  "last_name": "Dupont", "name": "Jean Dupont",  "email": "jean.dupont@example.com",  "phone": "0600000000", "city": "Paris"},
            {"first_name": "Marie", "last_name": "Curie",  "name": "Marie Curie",  "email": "marie.curie@example.com", "phone": "0612345678", "city": "Lyon"},
        ]
        for c in customers_seed:
            # clé idempotente : email
            get_or_create(session, Customer, **{"email": c["email"]}, defaults=c)
        session.commit()
        vlog("Customers OK", "👥")

        # ----------------------------------------------------
        # 🧂 INGREDIENTS + SUPPLIERS
        # ----------------------------------------------------
        suppliers_seed = [{"name": "SML Food Plastic"}, {"name": "Metro France"}]
        for s in suppliers_seed:
            get_or_create(session, Supplier, **{"name": s["name"]})
        session.commit()

        ingredients_seed = [
            {"name": "Riz Japonais", "unit": "kg"},
            {"name": "Saumon", "unit": "kg"},
            {"name": "Avocat", "unit": "kg"},
        ]
        for i in ingredients_seed:
            get_or_create(session, Ingredient, **{"name": i["name"]}, defaults=i)
        session.commit()
        vlog("Ingrédients & fournisseurs OK", "🥦")

        # ----------------------------------------------------
        # 🍣 MENU ITEMS (supplier_id requis)
        # ----------------------------------------------------
        default_supplier = session.execute(select(Supplier)).scalars().first()
        if not default_supplier:
            raise RuntimeError("Aucun supplier n'a été trouvé/inséré.")

        menu_items_seed = [
            {"name": "Sushi Saumon",     "ean": "1111", "category": "Plats préparés", "selling_price": 12.75, "supplier_id": default_supplier.id},
            {"name": "Poke Bowl Avocat", "ean": "2222", "category": "Plats préparés", "selling_price": 12.50, "supplier_id": default_supplier.id},
            {"name": "Sushi Mix",        "ean": "3333", "category": "Plats préparés", "selling_price": 10.90, "supplier_id": default_supplier.id},
            {"name": "Pizza Burrata",    "ean": "4444", "category": "Plats préparés", "selling_price": 11.10, "supplier_id": default_supplier.id},
        ]
        for m in menu_items_seed:
            get_or_create(session, MenuItem, **{"ean": m["ean"]}, defaults=m)
        session.commit()
        vlog("Menu items OK", "🍣")

        # ----------------------------------------------------
        # 💳 ORDERS + SALES
        # ----------------------------------------------------
        now = datetime.now()
        store = session.execute(select(Store).order_by(Store.id)).scalars().first()
        if not store:
            raise RuntimeError("Aucun store disponible pour créer une vente.")

        customer = session.execute(select(Customer).order_by(Customer.id)).scalars().first()
        sushi = session.execute(select(MenuItem).filter_by(name="Sushi Saumon")).scalars().first()

        # Commande
        order = Order(store_id=store.id, customer_id=customer.id, total_amount=round(sushi.selling_price * 2, 2))
        session.add(order)
        session.flush()

        # Vente (NB: sales.sales_date est DATETIME d'après ta DB)
        sale = Sale(
            store_id=store.id,
            order_id=order.id,
            menu_item_id=sushi.id,
            quantity=2,
            unit_price=sushi.selling_price,
            total_price=round(sushi.selling_price * 2, 2),
            sales_date=now,  # DATETIME OK
        )
        session.add(sale)
        session.commit()
        vlog("1 commande + 1 vente OK", "💳")

        # ----------------------------------------------------
        # 💰 Post-traitement coûts (optionnel)
        # ----------------------------------------------------
        print("\n💰 Mise à jour automatique des coûts (cost_price, total_cost)...")
        try:
            from backend.scripts.update_costs import main as update_costs_main  # type: ignore
            update_costs_main(ratio=RATIO, dry_run=DRY_RUN)
            print("✅ Coûts mis à jour avec succès.")
        except Exception as e:
            print(f"ℹ️ update_costs non exécuté : {e}")

        # ----------------------------------------------------
        # 🌤 WEATHER & FORECASTS (optionnel, mais utile tests)
        # ----------------------------------------------------
        if not NO_FORECAST:
            # Météo simple
            weather, created = get_or_create(
                session,
                WeatherData,
                date=now.date(),
                defaults={"location": store.city or "Bergerac", "temperature": 22.5, "condition": "sunny"},
            )
            session.commit()
            vlog("Weather OK", "🌤")

            # sales_forecasts (schéma réel : date, predicted_quantity, predicted_revenue, store_id, menu_item_id)
            # → on insère 2 lignes pour satisfaire les tests
            item2 = session.execute(select(MenuItem).filter_by(name="Poke Bowl Avocat")).scalars().first()
            if not item2:
                raise RuntimeError("MenuItem 'Poke Bowl Avocat' introuvable pour seed des prévisions.")

            def _ins_sf(menu_item_id: int, d: datetime, qty: float, rev: float):
                # Idempotent sur (store_id, menu_item_id, date)
                existing = session.execute(
                    select(SalesForecast).filter_by(store_id=store.id, menu_item_id=menu_item_id, date=d.date())
                ).scalars().first()
                if existing:
                    existing.predicted_quantity = qty
                    existing.predicted_revenue = rev
                    return existing
                sf = SalesForecast(
                    store_id=store.id,
                    menu_item_id=menu_item_id,
                    date=d.date(),
                    predicted_quantity=qty,
                    predicted_revenue=rev,
                )
                session.add(sf)
                session.flush()
                return sf

            sf1 = _ins_sf(sushi.id, now, 10.0, 100.0)
            sf2 = _ins_sf(item2.id, now + timedelta(days=1), 8.0, 80.0)
            session.commit()
            vlog("SalesForecasts OK", "📈")

            # forecast_details (schéma réel : sales_forecast_id, menu_item_id, store_id, forecast_date, hour, predicted_qty, predicted_revenue, ...)
            def _ins_fd(sf: SalesForecast, hour: int = 12):
                exists_fd = session.execute(
                    select(ForecastDetail).filter_by(sales_forecast_id=sf.id, hour=hour)
                ).scalars().first()
                if exists_fd:
                    exists_fd.predicted_qty = sf.predicted_quantity
                    exists_fd.predicted_revenue = sf.predicted_revenue
                    return exists_fd
                fd = ForecastDetail(
                    sales_forecast_id=sf.id,
                    menu_item_id=sf.menu_item_id,
                    store_id=sf.store_id,
                    forecast_date=sf.date,
                    hour=hour,
                    predicted_qty=sf.predicted_quantity,
                    predicted_revenue=sf.predicted_revenue,
                )
                session.add(fd)
                session.flush()
                return fd

            _ins_fd(sf1, 12)
            _ins_fd(sf2, 12)
            session.commit()
            vlog("ForecastDetails OK", "🧩")
        else:
            vlog("⏭️  Prévisions et météo ignorées (--no-forecast).", "⏭️")

    print("\n✅ Seed v3 exécuté avec succès.")

except SQLAlchemyError as e:
    session.rollback()
    print(f"❌ Erreur SQLAlchemy : {e}")
except Exception as e:
    session.rollback()
    print(f"💥 Erreur inattendue : {e}")
finally:
    session.close()
