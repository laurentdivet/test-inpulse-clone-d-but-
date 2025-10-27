#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🌱 Script : seed_database_v3.py (Délice’Go v11.1 Stable ✅)
------------------------------------------------------------
Remplit la base MySQL avec des données cohérentes :
 - Stores, Customers, Ingredients, MenuItems
 - Orders, Sales, CustomerOrders + Items
 - Weather + Forecasts

⚙️ Options CLI :
  --db-url URL     → URL SQLAlchemy
  --verbose        → logs détaillés
  --reset          → réinitialise la base avant le seed
  --ratio X        → ratio coût/vente (défaut 0.70)
  --dry-run        → simulation sans insertion
  --no-forecast    → ignore météo + prévisions
============================================================
"""

from __future__ import annotations
import os, sys, subprocess, random
from datetime import datetime, timedelta
from decimal import Decimal
from typing import Optional
from dotenv import load_dotenv
from sqlalchemy import select, create_engine, text
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.exc import SQLAlchemyError

# ============================================================
# 🧩 Parsing CLI
# ============================================================
def _arg(flag: str) -> bool:
    return flag in sys.argv

def _arg_val(flag: str, default: Optional[str] = None) -> Optional[str]:
    if flag in sys.argv:
        try:
            return sys.argv[sys.argv.index(flag) + 1]
        except Exception:
            return default
    return default

load_dotenv()

VERBOSE = _arg("--verbose")
RESET_DB = _arg("--reset")
DRY_RUN = _arg("--dry-run")
NO_FORECAST = _arg("--no-forecast")
DB_URL = _arg_val("--db-url", os.getenv("DATABASE_URL") or os.getenv("DB_URL"))

try:
    RATIO = float(_arg_val("--ratio", "0.70"))
except ValueError:
    print("⚠️  --ratio invalide, utilisation de 0.70")
    RATIO = 0.70

def vlog(msg: str, emoji="🔹"):
    if VERBOSE:
        print(f"{emoji} {msg}")

if not DB_URL:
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

# ============================================================
# 🧱 Imports modèles
# ============================================================
from backend.models import (  # noqa
    Store, Supplier, Ingredient, MenuItem, Recipe, RecipeIngredient,
    Customer, Order, OrderItem, Sale,
    CustomerOrder, CustomerOrderItem,
    SalesForecast, ForecastDetail, WeatherData,
)

# ============================================================
# 🧹 Réinitialisation optionnelle
# ============================================================
if RESET_DB:
    print("🧹 Réinitialisation complète de la base...")
    try:
        subprocess.run(
            [sys.executable, "backend/scripts/reset_database.py", "--db-url", DB_URL],
            check=True,
        )
        print("✅ Base réinitialisée avec succès.")
    except Exception as e:
        print(f"⚠️ Impossible d’exécuter reset_database.py : {e}")

print(f"\n🌱 Démarrage du seed v3 (ratio={RATIO:.2f}, dry_run={DRY_RUN}, forecast={'OFF' if NO_FORECAST else 'ON'})...\n")

# ============================================================
# 🔁 Helper idempotent
# ============================================================
def get_or_create(session: Session, model, defaults=None, **kwargs):
    stmt = select(model).filter_by(**kwargs)
    obj = session.execute(stmt).scalars().first()
    if obj:
        if defaults:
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
# 🚀 SEED PRINCIPAL
# ============================================================
session: Session = SessionLocal()
try:
    if not DRY_RUN:
        # ----------------------------------------------------
        # 🏪 STORES
        # ----------------------------------------------------
        for s in [
            {"name": "DéliceGo Bergerac", "code": "STR001", "city": "Bergerac"},
            {"name": "DéliceGo Athis-Mons", "code": "STR002", "city": "Athis-Mons"},
        ]:
            get_or_create(session, Store, **{"name": s["name"]}, defaults=s)
        session.commit()
        vlog("Stores OK", "🏪")

        # ----------------------------------------------------
        # 👥 CUSTOMERS
        # ----------------------------------------------------
        customers_seed = [
            {"first_name": "Jean", "last_name": "Dupont", "name": "Jean Dupont", "email": "jean.dupont@example.com", "phone": "0600000000", "city": "Paris"},
            {"first_name": "Marie", "last_name": "Curie", "name": "Marie Curie", "email": "marie.curie@example.com", "phone": "0612345678", "city": "Lyon"},
            {"first_name": "Luc", "last_name": "Martin", "name": "Luc Martin", "email": "luc.martin@example.com", "phone": "0622334455", "city": "Bordeaux"},
        ]
        for c in customers_seed:
            get_or_create(session, Customer, **{"email": c["email"]}, defaults=c)
        session.commit()
        vlog("Customers OK", "👥")

        # ----------------------------------------------------
        # 🧂 SUPPLIERS + INGREDIENTS
        # ----------------------------------------------------
        for s in [{"name": "SML Food Plastic"}, {"name": "Metro France"}]:
            get_or_create(session, Supplier, **{"name": s["name"]})
        session.commit()

        for i in [
            {"name": "Riz Japonais", "unit": "kg"},
            {"name": "Saumon", "unit": "kg"},
            {"name": "Avocat", "unit": "kg"},
        ]:
            get_or_create(session, Ingredient, **{"name": i["name"]}, defaults=i)
        session.commit()
        vlog("Fournisseurs & ingrédients OK", "🥦")

        # ----------------------------------------------------
        # 🍣 MENU ITEMS
        # ----------------------------------------------------
        supplier = session.execute(select(Supplier)).scalars().first()
        menu_items_seed = [
            {"name": "Sushi Saumon", "ean": "1111", "category": "Plats préparés", "selling_price": 12.75, "supplier_id": supplier.id},
            {"name": "Poke Bowl Avocat", "ean": "2222", "category": "Plats préparés", "selling_price": 12.50, "supplier_id": supplier.id},
            {"name": "Sushi Mix", "ean": "3333", "category": "Plats préparés", "selling_price": 10.90, "supplier_id": supplier.id},
            {"name": "Pizza Burrata", "ean": "4444", "category": "Plats préparés", "selling_price": 11.10, "supplier_id": supplier.id},
        ]
        for m in menu_items_seed:
            get_or_create(session, MenuItem, **{"ean": m["ean"]}, defaults=m)
        session.commit()
        vlog("Menu items OK", "🍣")

        # ----------------------------------------------------
        # 💳 SALES EXAMPLES
        # ----------------------------------------------------
        now = datetime.now()
        store = session.execute(select(Store).order_by(Store.id)).scalars().first()
        customer = session.execute(select(Customer).order_by(Customer.id)).scalars().first()
        sushi = session.execute(select(MenuItem).filter_by(name="Sushi Saumon")).scalars().first()

        order = Order(store_id=store.id, customer_id=customer.id, total_amount=sushi.selling_price * 2)
        session.add(order)
        session.flush()

        sale = Sale(
            store_id=store.id,
            order_id=order.id,
            menu_item_id=sushi.id,
            quantity=2,
            unit_price=sushi.selling_price,
            total_price=sushi.selling_price * 2,
            sales_date=now,
        )
        session.add(sale)
        session.commit()
        vlog("1 commande + 1 vente OK", "💳")

        # ----------------------------------------------------
        # 🛒 CUSTOMER ORDERS + ITEMS
        # ----------------------------------------------------
        print("\n🛒 Génération de commandes clients simulées...")
        stores = session.query(Store).all()
        customers = session.query(Customer).all()
        items = session.query(MenuItem).all()

        if stores and customers and items:
            for _ in range(5):
                store = random.choice(stores)
                customer = random.choice(customers)
                order = CustomerOrder(
                    store_id=store.id,
                    customer_id=customer.id,
                    status=random.choice(["pending", "confirmed", "delivered"]),
                    total_amount=Decimal("0.00"),
                    payment_method="CB",
                    payment_status="paid",
                )
                session.add(order)
                session.flush()

                total = Decimal("0.00")
                for _ in range(random.randint(1, 3)):
                    item = random.choice(items)
                    qty = random.randint(1, 3)
                    line_total = Decimal(item.selling_price) * qty
                    total += line_total
                    coi = CustomerOrderItem(
                        order_id=order.id,
                        menu_item_id=item.id,
                        quantity=qty,
                        unit_price=item.selling_price,
                        total_price=line_total,
                    )
                    session.add(coi)
                order.total_amount = total.quantize(Decimal("0.01"))
            session.commit()
            print("✅ Commandes clients simulées insérées avec succès.")
        else:
            print("⚠️ Données insuffisantes pour générer des commandes clients.")

        # ----------------------------------------------------
        # 💰 MISE À JOUR COÛTS
        # ----------------------------------------------------
        print("\n💰 Mise à jour automatique des coûts...")
        try:
            from backend.scripts.update_costs import main as update_costs_main
            update_costs_main(ratio=RATIO, dry_run=DRY_RUN)
            print("✅ Coûts mis à jour avec succès.")
        except Exception as e:
            print(f"ℹ️ update_costs ignoré : {e}")

        # ----------------------------------------------------
        # 🌤 WEATHER + FORECASTS
        # ----------------------------------------------------
        if not NO_FORECAST:
            weather, _ = get_or_create(
                session,
                WeatherData,
                date=now.date(),
                defaults={"location": store.city or "Bergerac", "temperature": 22.5, "condition": "sunny"},
            )
            session.commit()
            vlog("Weather OK", "🌤")

            poke = session.execute(select(MenuItem).filter_by(name="Poke Bowl Avocat")).scalars().first()

            def _ins_sf(menu_item_id, d, qty, rev):
                existing = session.execute(
                    select(SalesForecast).filter_by(store_id=store.id, menu_item_id=menu_item_id, date=d.date())
                ).scalars().first()
                if existing:
                    existing.predicted_quantity = qty
                    existing.predicted_revenue = rev
                    return existing
                sf = SalesForecast(store_id=store.id, menu_item_id=menu_item_id, date=d.date(),
                                   predicted_quantity=qty, predicted_revenue=rev)
                session.add(sf)
                session.flush()
                return sf

            sf1 = _ins_sf(sushi.id, now, 10.0, 100.0)
            sf2 = _ins_sf(poke.id, now + timedelta(days=1), 8.0, 80.0)
            session.commit()

            for sf in [sf1, sf2]:
                fd = ForecastDetail(
                    sales_forecast_id=sf.id,
                    menu_item_id=sf.menu_item_id,
                    store_id=sf.store_id,
                    forecast_date=sf.date,
                    hour=12,
                    predicted_qty=sf.predicted_quantity,
                    predicted_revenue=sf.predicted_revenue,
                )
                session.add(fd)
            session.commit()
            vlog("ForecastDetails OK", "📈")

    print("\n✅ Seed v3 exécuté avec succès.")

except SQLAlchemyError as e:
    session.rollback()
    print(f"❌ Erreur SQLAlchemy : {e}")
except Exception as e:
    session.rollback()
    print(f"💥 Erreur inattendue : {e}")
finally:
    session.close()
