#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🌱 Script de Seed v3 : Customer Orders & Items
------------------------------------------------------------
Injecte des données cohérentes pour :
 - CustomerOrder (commandes e-commerce)
 - CustomerOrderItem (lignes de commande avec produits)
 - Lien avec Customer, Store, MenuItem, DeliverySlot existants

Utilisation :
    python seed_customer_orders_v3.py

Prérequis :
    - Customers déjà présents en base
    - Stores déjà présents en base
    - MenuItems déjà présents en base
    - DeliverySlots (optionnel)
============================================================
"""

import sys
import os
from datetime import datetime, timedelta, date
from decimal import Decimal
import random

# Ajouter le chemin parent pour les imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from sqlalchemy import create_engine, select, func
from sqlalchemy.orm import sessionmaker, Session

from backend.db import Base
from backend.models.customer import Customer
from backend.models.customer_order import CustomerOrder
from backend.models.customer_order_item import CustomerOrderItem
from backend.models.menu_item import MenuItem
from backend.models.store import Store
from backend.models.delivery_slot import DeliverySlot


# ============================================================
# 🔧 Configuration Base de Données
# ============================================================

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "mysql+pymysql://root:password@localhost:3306/inpulse"
)

engine = create_engine(DATABASE_URL, echo=False)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


# ============================================================
# 📊 Données de Seed
# ============================================================

# Statuts possibles pour les commandes
ORDER_STATUSES = ["pending", "confirmed", "preparing", "ready", "delivered", "cancelled"]

# Méthodes de paiement
PAYMENT_METHODS = ["CB", "Espèces", "PayPal", "Stripe", "Apple Pay", "Google Pay"]

# Statuts de paiement
PAYMENT_STATUSES = ["pending", "paid", "refunded"]


# ============================================================
# 🌱 Fonctions de Seed
# ============================================================

def seed_customer_orders(session: Session, nb_orders: int = 50) -> list[CustomerOrder]:
    """
    Crée des commandes e-commerce cohérentes.
    
    Args:
        session: Session SQLAlchemy
        nb_orders: Nombre de commandes à créer
        
    Returns:
        Liste des CustomerOrder créées
    """
    print(f"\n🛒 Création de {nb_orders} commandes e-commerce...")
    
    # Récupérer les données existantes
    customers = session.execute(select(Customer)).scalars().all()
    stores = session.execute(select(Store)).scalars().all()
    delivery_slots = session.execute(select(DeliverySlot)).scalars().all()
    
    if not customers:
        print("❌ Aucun client trouvé ! Créer d'abord des clients.")
        return []
    
    if not stores:
        print("⚠️ Aucun magasin trouvé ! Utilisation de store_id = NULL")
    
    orders_created = []
    
    # Générer commandes sur les 90 derniers jours
    end_date = datetime.now()
    start_date = end_date - timedelta(days=90)
    
    for i in range(nb_orders):
        # Sélection aléatoire
        customer = random.choice(customers)
        store = random.choice(stores) if stores else None
        delivery_slot = random.choice(delivery_slots) if delivery_slots else None
        
        # Date aléatoire dans les 90 derniers jours
        random_days = random.randint(0, 90)
        order_date = end_date - timedelta(days=random_days)
        
        # Statut avec pondération réaliste
        status_weights = {
            "delivered": 0.60,      # 60% livrées
            "confirmed": 0.15,      # 15% confirmées
            "preparing": 0.10,      # 10% en préparation
            "ready": 0.05,          # 5% prêtes
            "cancelled": 0.08,      # 8% annulées
            "pending": 0.02,        # 2% en attente
        }
        status = random.choices(
            list(status_weights.keys()),
            weights=list(status_weights.values())
        )[0]
        
        # Méthode de paiement
        payment_method = random.choice(PAYMENT_METHODS)
        
        # Statut paiement selon statut commande
        if status in ["delivered", "confirmed", "preparing", "ready"]:
            payment_status = "paid"
        elif status == "cancelled":
            payment_status = random.choice(["refunded", "pending"])
        else:
            payment_status = "pending"
        
        # Créer la commande (total_amount sera calculé après ajout des items)
        order = CustomerOrder(
            customer_id=customer.id,
            store_id=store.id if store else None,
            delivery_slot_id=delivery_slot.id if delivery_slot else None,
            total_amount=Decimal("0.00"),  # Sera mis à jour
            status=status,
            payment_method=payment_method,
            payment_status=payment_status,
            created_at=order_date,
            updated_at=order_date,
        )
        
        session.add(order)
        session.flush()  # Pour obtenir l'ID
        
        orders_created.append(order)
        
        if (i + 1) % 10 == 0:
            print(f"  ✅ {i + 1} commandes créées...")
    
    session.commit()
    print(f"✅ {len(orders_created)} commandes e-commerce créées avec succès !\n")
    
    return orders_created


def seed_customer_order_items(
    session: Session,
    orders: list[CustomerOrder],
    min_items: int = 1,
    max_items: int = 8
) -> list[CustomerOrderItem]:
    """
    Crée des lignes de commande cohérentes avec les MenuItem.
    
    Args:
        session: Session SQLAlchemy
        orders: Liste des CustomerOrder à remplir
        min_items: Nombre minimum d'articles par commande
        max_items: Nombre maximum d'articles par commande
        
    Returns:
        Liste des CustomerOrderItem créées
    """
    print(f"📦 Création des lignes de commande (CustomerOrderItem)...")
    
    # Récupérer les produits disponibles
    menu_items = session.execute(
        select(MenuItem).where(MenuItem.is_active == True)
    ).scalars().all()
    
    if not menu_items:
        print("❌ Aucun MenuItem actif trouvé !")
        return []
    
    items_created = []
    
    for order in orders:
        # Nombre d'articles dans cette commande
        nb_items = random.randint(min_items, max_items)
        
        # Sélectionner des produits uniques pour cette commande
        selected_items = random.sample(
            menu_items,
            min(nb_items, len(menu_items))
        )
        
        order_total = Decimal("0.00")
        
        for menu_item in selected_items:
            # Quantité aléatoire (1-5 unités par produit)
            quantity = random.randint(1, 5)
            
            # Prix unitaire (utiliser le prix du MenuItem)
            unit_price = Decimal(str(menu_item.selling_price or 0.0))
            
            # Total ligne
            total_price = unit_price * Decimal(quantity)
            
            # Créer l'item
            item = CustomerOrderItem(
                order_id=order.id,
                menu_item_id=menu_item.id,
                quantity=quantity,
                unit_price=unit_price,
                total_price=total_price,
                created_at=order.created_at,
                updated_at=order.created_at,
            )
            
            session.add(item)
            items_created.append(item)
            
            # Cumuler le total de la commande
            order_total += total_price
        
        # Mettre à jour le total de la commande
        order.total_amount = order_total.quantize(Decimal("0.01"))
    
    session.commit()
    print(f"✅ {len(items_created)} lignes de commande créées avec succès !\n")
    
    return items_created


def seed_delivery_slots(session: Session, nb_days: int = 14) -> list[DeliverySlot]:
    """
    Crée des créneaux de livraison pour les N prochains jours.
    
    Args:
        session: Session SQLAlchemy
        nb_days: Nombre de jours à couvrir
        
    Returns:
        Liste des DeliverySlot créés
    """
    print(f"\n📅 Création de créneaux de livraison pour {nb_days} jours...")
    
    # Vérifier s'il existe déjà des slots
    existing = session.execute(select(DeliverySlot)).scalars().all()
    if existing:
        print(f"⚠️ {len(existing)} créneaux déjà existants, ils seront réutilisés.")
        return existing
    
    slots_created = []
    
    # Créneaux horaires standards
    time_slots = [
        ("08:00:00", "10:00:00"),
        ("10:00:00", "12:00:00"),
        ("12:00:00", "14:00:00"),
        ("14:00:00", "16:00:00"),
        ("16:00:00", "18:00:00"),
        ("18:00:00", "20:00:00"),
    ]
    
    start_date = date.today()
    
    for day_offset in range(nb_days):
        slot_date = start_date + timedelta(days=day_offset)
        
        for start_time, end_time in time_slots:
            # Max commandes par créneau (aléatoire 10-20)
            max_orders = random.randint(10, 20)
            
            # Disponibilité (90% disponibles)
            available = random.random() < 0.9
            
            slot = DeliverySlot(
                date=slot_date,
                start_time=start_time,
                end_time=end_time,
                max_orders=max_orders,
                available=available,
            )
            
            session.add(slot)
            slots_created.append(slot)
    
    session.commit()
    print(f"✅ {len(slots_created)} créneaux de livraison créés !\n")
    
    return slots_created


def display_stats(session: Session):
    """Affiche des statistiques sur les données créées."""
    print("\n" + "=" * 60)
    print("📊 STATISTIQUES DES DONNÉES SEED")
    print("=" * 60)
    
    # Commandes
    nb_orders = session.execute(select(func.count(CustomerOrder.id))).scalar()
    print(f"  🛒 Commandes e-commerce : {nb_orders}")
    
    # Items
    nb_items = session.execute(select(func.count(CustomerOrderItem.id))).scalar()
    print(f"  📦 Lignes de commande : {nb_items}")
    
    # CA total
    total_revenue = session.execute(
        select(func.sum(CustomerOrder.total_amount))
        .where(CustomerOrder.status.in_(["confirmed", "delivered"]))
    ).scalar() or 0
    print(f"  💰 CA total (livré/confirmé) : {total_revenue:.2f} €")
    
    # Panier moyen
    avg_order_value = session.execute(
        select(func.avg(CustomerOrder.total_amount))
    ).scalar() or 0
    print(f"  🧺 Panier moyen : {avg_order_value:.2f} €")
    
    # Par statut
    print(f"\n  📊 Répartition par statut :")
    for status in ORDER_STATUSES:
        count = session.execute(
            select(func.count(CustomerOrder.id))
            .where(CustomerOrder.status == status)
        ).scalar()
        if count > 0:
            print(f"    - {status.capitalize():15} : {count:3} commandes")
    
    # Top 5 produits
    print(f"\n  🏆 Top 5 produits les plus vendus :")
    top_items = session.execute(
        select(
            MenuItem.name,
            func.sum(CustomerOrderItem.quantity).label("qty"),
            func.sum(CustomerOrderItem.total_price).label("revenue")
        )
        .join(CustomerOrderItem, MenuItem.id == CustomerOrderItem.menu_item_id)
        .group_by(MenuItem.id, MenuItem.name)
        .order_by(func.sum(CustomerOrderItem.quantity).desc())
        .limit(5)
    ).all()
    
    for idx, (name, qty, revenue) in enumerate(top_items, 1):
        print(f"    {idx}. {name:30} : {int(qty):4} unités ({revenue:.2f} €)")
    
    print("\n" + "=" * 60 + "\n")


# ============================================================
# 🚀 Main : Exécution du Seed
# ============================================================

def main():
    """Point d'entrée principal du script de seed."""
    print("\n" + "=" * 60)
    print("🌱 SEED v3 : Customer Orders & Items")
    print("=" * 60 + "\n")
    
    # Créer une session
    session = SessionLocal()
    
    try:
        # 1️⃣ Créer des créneaux de livraison (si nécessaire)
        delivery_slots = seed_delivery_slots(session, nb_days=30)
        
        # 2️⃣ Créer des commandes e-commerce
        orders = seed_customer_orders(session, nb_orders=100)
        
        if not orders:
            print("❌ Aucune commande créée. Vérifier les prérequis.")
            return
        
        # 3️⃣ Créer les lignes de commande avec produits
        items = seed_customer_order_items(
            session,
            orders,
            min_items=2,
            max_items=6
        )
        
        # 4️⃣ Afficher les statistiques
        display_stats(session)
        
        print("✅ Seed v3 terminé avec succès !\n")
        print("🔍 Vérification SQL :")
        print("   SELECT * FROM customer_orders ORDER BY created_at DESC LIMIT 10;")
        print("   SELECT * FROM customer_order_items LIMIT 20;")
        print("   SELECT * FROM view_customer_orders_summary;\n")
        
    except Exception as e:
        print(f"\n❌ Erreur lors du seed : {e}")
        session.rollback()
        raise
    
    finally:
        session.close()


if __name__ == "__main__":
    main()
