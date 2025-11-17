#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🌱 Script de Seed v3 — Customer Orders & Items (Délice’Go v14)
------------------------------------------------------------
Injecte :

 - CustomerOrder
 - CustomerOrderItem
 - DeliverySlot (si absent)

Pré-requis :
 - Customers
 - Stores
 - MenuItems

Exécution :
    python seed_customer_orders_v3.py
============================================================
"""

import sys
import os
import random
from datetime import datetime, timedelta, date
from decimal import Decimal

from sqlalchemy import create_engine, select, func
from sqlalchemy.orm import sessionmaker, Session

# 📌 Correct Base import
from backend.core.database import Base

from backend.models.customer import Customer
from backend.models.customer_order import CustomerOrder
from backend.models.customer_order_item import CustomerOrderItem
from backend.models.menu_item import MenuItem
from backend.models.store import Store
from backend.models.delivery_slot import DeliverySlot


# ============================================================
# 🔧 CONFIGURATION BDD
# ============================================================

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "mysql+pymysql://inpulse:SuperMotDePasseAI2025!@127.0.0.1:3306/inpulse"
)

engine = create_engine(DATABASE_URL, echo=False, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


# ============================================================
# 📦 Données de base
# ============================================================

ORDER_STATUSES = ["pending", "confirmed", "preparing", "ready", "delivered", "cancelled"]
PAYMENT_METHODS = ["CB", "Espèces", "PayPal", "Stripe", "Apple Pay", "Google Pay"]
PAYMENT_STATUSES = ["pending", "paid", "refunded"]


# ============================================================
# 🌱 SEED : DeliverySlots
# ============================================================

def seed_delivery_slots(session: Session, nb_days: int = 14) -> list[DeliverySlot]:
    print(f"\n📅 Création créneaux livraison (pour {nb_days} jours)")

    existing = session.execute(select(DeliverySlot)).scalars().all()
    if existing:
        print(f"⚠️ {len(existing)} créneaux déjà présents → réutilisation")
        return existing

    slots_created = []

    time_slots = [
        ("08:00:00", "10:00:00"),
        ("10:00:00", "12:00:00"),
        ("12:00:00", "14:00:00"),
        ("14:00:00", "16:00:00"),
        ("16:00:00", "18:00:00"),
        ("18:00:00", "20:00:00"),
    ]

    start = date.today()

    for d in range(nb_days):
        day = start + timedelta(days=d)

        for s, e in time_slots:
            slot = DeliverySlot(
                date=day,
                start_time=s,
                end_time=e,
                max_orders=random.randint(10, 20),
                available=random.random() < 0.90,
            )
            session.add(slot)
            slots_created.append(slot)

    session.commit()
    print(f"✅ {len(slots_created)} créneaux créés")
    return slots_created


# ============================================================
# 🌱 SEED : Customer Orders
# ============================================================

def seed_customer_orders(session: Session, nb_orders: int = 50) -> list[CustomerOrder]:
    print(f"\n🛒 Création de {nb_orders} commandes e-commerce...")

    customers = session.execute(select(Customer)).scalars().all()
    stores = session.execute(select(Store)).scalars().all()
    slots = session.execute(select(DeliverySlot)).scalars().all()

    if not customers:
        print("❌ Aucun client trouvé → Seed stoppé.")
        return []

    end = datetime.now()
    start = end - timedelta(days=90)

    orders = []

    status_weights = {
        "delivered": 0.60,
        "confirmed": 0.15,
        "preparing": 0.10,
        "ready": 0.05,
        "cancelled": 0.08,
        "pending": 0.02,
    }

    for i in range(nb_orders):
        customer = random.choice(customers)
        store = random.choice(stores) if stores else None
        slot = random.choice(slots) if slots else None

        order_date = end - timedelta(days=random.randint(0, 90))
        status = random.choices(list(status_weights), weights=status_weights.values())[0]

        # Paiement
        if status in ("delivered", "confirmed", "preparing", "ready"):
            payment_status = "paid"
        elif status == "cancelled":
            payment_status = random.choice(["pending", "refunded"])
        else:
            payment_status = "pending"

        order = CustomerOrder(
            customer_id=customer.id,
            store_id=store.id if store else None,
            delivery_slot_id=slot.id if slot else None,
            total_amount=Decimal("0.00"),
            status=status,
            payment_method=random.choice(PAYMENT_METHODS),
            payment_status=payment_status,
            created_at=order_date,
            updated_at=order_date,
        )

        session.add(order)
        session.flush()  # récupère l’ID
        orders.append(order)

        if (i + 1) % 10 == 0:
            print(f"  ✔️ {i + 1}/{nb_orders} commandes")

    session.commit()
    print(f"✅ {len(orders)} commandes créées")
    return orders


# ============================================================
# 🌱 SEED : Customer Order Items
# ============================================================

def seed_customer_order_items(
    session: Session,
    orders: list[CustomerOrder],
    min_items: int = 1,
    max_items: int = 6
) -> list[CustomerOrderItem]:

    print("\n📦 Création des lignes CustomerOrderItem...")

    menu_items = session.execute(
        select(MenuItem).where(MenuItem.is_active == True)
    ).scalars().all()

    if not menu_items:
        print("❌ Aucun MenuItem actif → impossible de créer les lignes.")
        return []

    items_created = []

    for order in orders:
        nb = random.randint(min_items, max_items)
        selected = random.sample(menu_items, min(nb, len(menu_items)))

        order_total = Decimal("0.00")

        for mi in selected:
            quantity = random.randint(1, 5)
            unit_price = Decimal(str(mi.selling_price or 0.0))
            total = unit_price * quantity

            item = CustomerOrderItem(
                order_id=order.id,
                menu_item_id=mi.id,
                quantity=quantity,
                unit_price=unit_price,
                total_price=total,
                created_at=order.created_at,
                updated_at=order.created_at,
            )

            session.add(item)
            items_created.append(item)
            order_total += total

        order.total_amount = order_total.quantize(Decimal("0.01"))

    session.commit()
    print(f"✅ {len(items_created)} lignes créées")
    return items_created


# ============================================================
# 📊 Statistiques
# ============================================================

def display_stats(session: Session):
    print("\n" + "=" * 60)
    print("📊 STATISTIQUES SEED")
    print("=" * 60)

    nb_orders = session.scalar(select(func.count(CustomerOrder.id)))
    nb_items = session.scalar(select(func.count(CustomerOrderItem.id)))
    revenue = session.scalar(
        select(func.sum(CustomerOrder.total_amount))
        .where(CustomerOrder.status.in_(["confirmed", "delivered"]))
    ) or 0

    print(f"🛒 Commandes         : {nb_orders}")
    print(f"📦 Lignes commandes  : {nb_items}")
    print(f"💰 CA livrées/confirmées : {revenue:.2f} €")

    avg = session.scalar(select(func.avg(CustomerOrder.total_amount))) or 0
    print(f"🧺 Panier moyen      : {avg:.2f} €")

    print("\n🏆 Top 5 produits :")
    top = session.execute(
        select(
            MenuItem.name,
            func.sum(CustomerOrderItem.quantity),
            func.sum(CustomerOrderItem.total_price),
        )
        .join(CustomerOrderItem, MenuItem.id == CustomerOrderItem.menu_item_id)
        .group_by(MenuItem.id)
        .order_by(func.sum(CustomerOrderItem.quantity).desc())
        .limit(5)
    ).all()

    for i, (name, qty, revenue) in enumerate(top, 1):
        print(f"  {i}. {name:25} — {int(qty)} unités — {revenue:.2f} €")

    print("=" * 60 + "\n")


# ============================================================
# 🚀 MAIN
# ============================================================

def main():
    print("\n" + "=" * 60)
    print("🌱 SEED v3 — Customer Orders & Items")
    print("=" * 60 + "\n")

    session = SessionLocal()

    try:
        slots = seed_delivery_slots(session, nb_days=30)
        orders = seed_customer_orders(session, nb_orders=120)
        if orders:
            seed_customer_order_items(session, orders, min_items=2, max_items=6)

        display_stats(session)

        print("🎉 Seed terminé avec succès !")

    except Exception as e:
        print(f"❌ ERREUR : {e}")
        session.rollback()
        raise

    finally:
        session.close()


if __name__ == "__main__":
    main()
