# backend/sync_sales.py
import os
import random
from datetime import datetime, timedelta

from sqlalchemy.orm import Session
from db import SessionLocal
from backend.models.orders import Order
from backend.models.order_items import OrderItem
from backend.models.sales import Sale
from backend.models.menu_item import MenuItem

# === Générer des ventes factices (option dev) ===
def generate_fake_sales(db: Session, days: int = 7, nb_orders_per_day: int = 10):
    """
    Génère des ventes factices sur X jours.
    """
    menu_items = db.query(MenuItem).all()
    if not menu_items:
        print("⚠️ Aucun produit trouvé dans menu_items, impossible de générer des ventes.")
        return

    for d in range(days):
        date = datetime.utcnow() - timedelta(days=d)
        for _ in range(nb_orders_per_day):
            item = random.choice(menu_items)
            qty = random.randint(1, 3)
            total = round(item.selling_price * qty, 2)

            sale = Sale(
                order_id=random.randint(1000, 9999),
                menu_item_id=item.id,
                quantity=qty,
                total=total,
                order_date=date,
                is_fake=True,
            )
            db.add(sale)
    db.commit()
    print(f"✅ {days * nb_orders_per_day} ventes factices insérées.")


# === Synchroniser les ventes depuis orders + order_items ===
def sync_real_sales(db: Session):
    """
    Copie toutes les ventes depuis `orders` et `order_items` vers `sales`.
    """
    # Récupérer tous les order_items avec jointure
    items = (
        db.query(OrderItem, Order, MenuItem)
        .join(Order, OrderItem.order_id == Order.id)
        .join(MenuItem, OrderItem.menu_item_id == MenuItem.id)
        .all()
    )

    inserted = 0
    for oi, order, menu_item in items:
        # Vérifier si la vente existe déjà
        exists = (
            db.query(Sale)
            .filter_by(order_id=order.id, menu_item_id=menu_item.id)
            .first()
        )
        if exists:
            continue

        sale = Sale(
            order_id=order.id,
            menu_item_id=menu_item.id,
            quantity=oi.quantity,
            total=oi.total_price,
            order_date=order.created_at,
            is_fake=False,
        )
        db.add(sale)
        inserted += 1

    db.commit()
    print(f"✅ {inserted} ventes réelles synchronisées depuis orders.")


if __name__ == "__main__":
    db = SessionLocal()

    print("=== 🔄 Synchronisation des ventes ===")

    # Étape 1 : synchroniser les réelles
    sync_real_sales(db)

    # Étape 2 : générer du fake si vide (optionnel)
    if db.query(Sale).count() == 0:
        print("⚠️ Aucune vente trouvée, génération de données factices...")
        generate_fake_sales(db)

    print("🎉 Synchronisation terminée.")
    db.close()
