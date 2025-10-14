#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🧩 Inpulse-AI Clone — Seed d'historique de ventes (90 jours)
------------------------------------------------------------
- Idempotent (pas de doublons)
- Liaisons aux stores existants
- Détection auto local vs Docker (DB_HOST)
- Crée/associe Orders + OrderItems + Sales cohérents
============================================================
"""

from __future__ import annotations
import os
import socket
import random
from datetime import date, timedelta, datetime

from dotenv import load_dotenv
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy import and_, func

# -------------------------------------------------------------------
# ⚙️ .env + détection Docker/Local AVANT d'importer db (très important)
# -------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.abspath(os.path.join(BASE_DIR, ".."))
dotenv_path = os.path.join(ROOT_DIR, ".env")
if os.path.exists(dotenv_path):
    load_dotenv(dotenv_path)

def detect_env() -> str:
    """Retourne 'docker' si on tourne dans un conteneur, sinon 'local'."""
    if os.path.exists("/.dockerenv"):
        return "docker"
    try:
        h = socket.gethostname().lower()
        if "inpulse" in h or "docker" in h:
            return "docker"
    except Exception:
        pass
    return "local"

_context = detect_env()
_curr_host = os.getenv("DB_HOST")
if _context == "local" and _curr_host == "db":
    os.environ["DB_HOST"] = "127.0.0.1"
    print("💡 Exécution locale détectée — DB_HOST → 127.0.0.1")
elif _context == "docker" and _curr_host != "db":
    os.environ["DB_HOST"] = "db"
    print("🐳 Exécution Docker détectée — DB_HOST → db")

# -------------------------------------------------------------------
# 🔗 Imports après configuration env
# -------------------------------------------------------------------
# On supporte les 2 modes d'exécution:
# - `PYTHONPATH=/app python3 backend/seed_sales_history.py`
# - `python backend/seed_sales_history.py` depuis la racine projet
try:
    from db import Base, engine, SessionLocal
    from backend.models import (
        Store, Customer, MenuItem, Order, OrderItem, Sale
    )
except Exception:
    # fallback si lancé depuis la racine sans PYTHONPATH
    from backend.db import Base, engine, SessionLocal
    from backend.models import (
        Store, Customer, MenuItem, Order, OrderItem, Sale
    )

# -------------------------------------------------------------------
# 🔧 Session
# -------------------------------------------------------------------
Base.metadata.create_all(engine)
session = SessionLocal()

# -------------------------------------------------------------------
# 🧰 Helpers idempotents
# -------------------------------------------------------------------
def get_or_create(session, model, defaults=None, **filters):
    inst = session.query(model).filter_by(**filters).first()
    if inst:
        return inst, False
    params = dict(filters)
    if defaults:
        params.update(defaults)
    inst = model(**params)
    session.add(inst)
    session.commit()
    session.refresh(inst)
    return inst, True

def weekday_factor(d: date) -> float:
    """Amplifie les ventes le week-end, calme en semaine."""
    wd = d.weekday()  # 0 = Lundi ... 6 = Dimanche
    if wd in (5, 6):       # Samedi/Dimanche
        return random.uniform(1.3, 1.7)
    elif wd == 4:          # Vendredi
        return random.uniform(1.1, 1.4)
    elif wd == 2:          # Mercredi (léger pick pour déj)
        return random.uniform(1.0, 1.2)
    else:                  # Lundi/Mardi/Jeudi
        return random.uniform(0.7, 1.0)

def base_qty_by_category(category: str) -> tuple[int, int]:
    """Bornes de qty selon catégories (très simple / heuristique)."""
    c = (category or "").lower()
    if "dessert" in c:
        return (2, 10)
    if "italien" in c or "pizza" in c:
        return (5, 15)
    if "asiat" in c or "poke" in c or "bow" in c:
        return (4, 12)
    return (2, 10)

# -------------------------------------------------------------------
# 🧾 Seed Historique
# -------------------------------------------------------------------
def seed_sales_history(days: int = 90, max_items_per_store_day: int = 5):
    """
    Génère un historique de ventes réaliste sur N jours pour chaque store.
    - Idempotent: on vérifie l'existence d'une Sale par (date, store, menu_item)
    - Crée un Order (par store & date & client démo) si besoin
    - Crée des OrderItem correspondants (idempotent)
    """
    # --- Pré-requis : stores & produits
    stores = session.query(Store).order_by(Store.id.asc()).all()
    if not stores:
        raise RuntimeError("Aucun store trouvé — merci d'en créer avant de lancer ce seed.")
    menu_items = session.query(MenuItem).order_by(MenuItem.id.asc()).all()
    if not menu_items:
        raise RuntimeError("Aucun MenuItem trouvé — merci d'en créer avant de lancer ce seed.")
    # Client démo
    demo_customer, _ = get_or_create(
        session, Customer,
        name="Client Inpulse Demo",
        defaults={"email": "demo.client@inpulse.ai"}
    )

    start = date.today() - timedelta(days=days)
    created_sales = 0
    created_orders = 0
    created_items = 0
    skipped_sales = 0

    print(f"📆 Génération de ventes du {start} au {date.today()-timedelta(days=1)}")
    rng = list(range(days))
    random.shuffle(rng)  # petite randomisation de l’ordre pour le fun

    for offset in sorted(rng):
        d = start + timedelta(days=offset)
        for store in stores:
            # on sélectionne quelques items par jour & store
            items_today = random.sample(
                menu_items,
                k=min(max_items_per_store_day, len(menu_items))
            )
            # Order idempotent: un order par (date, store, customer demo)
            order = session.query(Order).filter(
                and_(
                    func.date(Order.created_at) == d,
                    Order.customer_id == demo_customer.id,
                    Order.store_id == store.id if hasattr(Order, "store_id") else True
                )
            ).order_by(Order.id.asc()).first()

            if not order:
                order_defaults = {
                    "total_amount": 0.0,
                    "status": "completed"
                }
                # si Order possède un champ store_id, on le renseigne
                if hasattr(Order, "store_id"):
                    order, created = get_or_create(
                        session, Order,
                        customer_id=demo_customer.id,
                        store_id=store.id,
                        defaults=order_defaults
                    )
                else:
                    order, created = get_or_create(
                        session, Order,
                        customer_id=demo_customer.id,
                        defaults=order_defaults
                    )
                created_orders += int(created)
                # forcer created_at à la date d
                try:
                    session.execute(
                        Order.__table__.update()
                        .where(Order.id == order.id)
                        .values(created_at=datetime(d.year, d.month, d.day, 12, 0, 0))
                    )
                    session.commit()
                except Exception:
                    session.rollback()

            running_total = float(order.total_amount or 0.0)

            for mi in items_today:
                # Idempotence Sale
                existing_sale = session.query(Sale).filter_by(
                    sale_date=d, store_id=store.id, menu_item_id=mi.id
                ).first()
                if existing_sale:
                    skipped_sales += 1
                    continue

                qmin, qmax = base_qty_by_category(mi.category or "")
                qty = int(round(random.uniform(qmin, qmax) * weekday_factor(d)))
                qty = max(0, qty)

                price = float(getattr(mi, "selling_price", 0.0) or 0.0)
                revenue = round(qty * price, 2)

                # OrderItem idempotent (un par order/menu_item à cette date & store)
                oi = session.query(OrderItem).filter_by(
                    order_id=order.id, menu_item_id=mi.id
                ).first()
                if not oi:
                    oi = OrderItem(
                        order_id=order.id,
                        menu_item_id=mi.id,
                        quantity=qty,
                        total_price=revenue,
                    )
                    session.add(oi)
                    try:
                        session.commit()
                        created_items += 1
                    except SQLAlchemyError:
                        session.rollback()

                # Sale (crée la ligne de vente liée à l’order et au store)
                sale = Sale(
                    order_id=order.id,
                    menu_item_id=mi.id,
                    store_id=store.id,
                    quantity=qty,
                    revenue=revenue,
                    sale_date=d,
                    source_system="seed-history"
                )
                # marge simple ~40% du CA comme coût recette
                try:
                    sale.compute_margin(recipe_cost=round(revenue * 0.4, 2))
                except Exception:
                    pass

                session.add(sale)
                try:
                    session.commit()
                    created_sales += 1
                    running_total += revenue
                    print(f"📈 {d} | 🏪 {store.name} | 🍽️ {mi.name} | qty={qty} | 💶 {revenue:.2f}")
                except SQLAlchemyError as e:
                    session.rollback()
                    print(f"⚠️  Échec insert sale ({d}, {store.name}, {mi.name}) : {e}")

            # Mise à jour du total de commande une seule fois par store/date
            try:
                session.query(Order).filter(Order.id == order.id).update(
                    {"total_amount": round(running_total, 2)}
                )
                session.commit()
            except SQLAlchemyError:
                session.rollback()

    print("\n✅ Terminé.")
    print(f" - Ventes créées : {created_sales}")
    print(f" - Ventes ignorées (déjà présentes) : {skipped_sales}")
    print(f" - Orders créés : {created_orders}")
    print(f" - OrderItems créés : {created_items}")


# -------------------------------------------------------------------
# 🚀 Main
# -------------------------------------------------------------------
if __name__ == "__main__":
    try:
        print("✅ Connexion DB OK — lancement du seed d'historique…")
        seed_sales_history(days=90, max_items_per_store_day=4)
        print("🎉 Seed d'historique terminé avec succès.")
    except Exception as e:
        session.rollback()
        print(f"❌ Erreur critique durant le seed d'historique : {e}")
    finally:
        session.close()
        print("🧹 Session SQLAlchemy fermée proprement.")
