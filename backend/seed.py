#!/usr/bin/env python3
"""
🧩 Inpulse-AI Clone — Script de Seed Idempotent
-----------------------------------------------
Peuple la base MySQL avec des données de démonstration cohérentes.
Chaque insertion est idempotente (aucun doublon possible).
"""

import os
import random
from datetime import date, timedelta
from sqlalchemy.exc import SQLAlchemyError
from db import Base, engine, SessionLocal
from models import (
    Supplier, MenuItem, Customer, InventoryItem,
    Purchase, Ingredient, Recipe, SupplierOrder,
    Order, OrderItem, SupplierItem, RecipeIngredient,
    SalesForecast
)

# ==========================================================
# ⚙️ Initialisation
# ==========================================================
Base.metadata.create_all(engine)
session = SessionLocal()


# ==========================================================
# 🧰 Utilitaire idempotent
# ==========================================================
def get_or_create(session, model, defaults=None, **kwargs):
    """Retourne un objet existant ou le crée s’il n’existe pas."""
    instance = session.query(model).filter_by(**kwargs).first()
    if instance:
        return instance, False
    params = dict(kwargs)
    if defaults:
        params.update(defaults)
    instance = model(**params)
    session.add(instance)
    session.commit()
    session.refresh(instance)
    return instance, True


# ==========================================================
# 🧱 SEEDS DE BASE
# ==========================================================
def seed_suppliers():
    suppliers_data = [
        {"name": "Maraîcher Paris", "email": "contact@maraicher.fr", "phone": "+33 1 11 22 33 44"},
        {"name": "Boucherie Rungis", "email": "boucherie@rungis.fr", "phone": "+33 1 55 66 77 88"},
        {"name": "Poissonnerie Bretagne", "email": "poisson@bretagne.fr", "phone": "+33 2 22 33 44 55"},
    ]
    for data in suppliers_data:
        supplier, created = get_or_create(session, Supplier, **data)
        print(f"{'✅ Ajouté' if created else '↔️ Déjà présent'} : {supplier.name}")
    return session.query(Supplier).all()


def seed_menu_items():
    items_data = [
        {"name": "Pizza Margherita", "category": "Italien", "selling_price": 12.5},
        {"name": "Tiramisu", "category": "Dessert", "selling_price": 6.0},
        {"name": "Poke Bowl Saumon", "category": "Asiatique", "selling_price": 14.0},
    ]
    for data in items_data:
        item, created = get_or_create(session, MenuItem, **data)
        print(f"{'✅ Ajouté' if created else '↔️ Déjà présent'} : {item.name}")
    return session.query(MenuItem).all()


def seed_customers():
    customers_data = [
        {"name": "Jean Dupont", "email": "jean.dupont@example.com"},
        {"name": "Marie Curie", "email": "marie.curie@example.com"},
        {"name": "Paul Martin", "email": "paul.martin@example.com"},
    ]
    for data in customers_data:
        cust, created = get_or_create(session, Customer, **data)
        print(f"{'✅ Ajouté' if created else '↔️ Déjà présent'} : {cust.name}")
    return session.query(Customer).all()


def seed_inventory():
    inventory_data = [
        {"name": "Tomate Roma", "ean": "1234567890123", "unit": "kg", "unit_price": 2.5},
        {"name": "Mozzarella Bufala", "ean": "9876543210987", "unit": "kg", "unit_price": 8.0},
        {"name": "Saumon Label Rouge", "ean": "1122334455667", "unit": "kg", "unit_price": 20.0},
    ]
    objs = []
    for data in inventory_data:
        inv, created = get_or_create(session, InventoryItem, **data)
        print(f"{'✅ Ajouté' if created else '↔️ Déjà présent'} : {inv.name}")
        objs.append(inv)
    return objs


def seed_supplier_items(suppliers, inventory_items):
    mapping = [
        {"supplier_name": "Maraîcher Paris", "item_name": "Tomate Roma", "price": 2.0},
        {"supplier_name": "Maraîcher Paris", "item_name": "Mozzarella Bufala", "price": 7.5},
        {"supplier_name": "Boucherie Rungis", "item_name": "Saumon Label Rouge", "price": 18.0},
    ]
    for data in mapping:
        supplier = next((s for s in suppliers if s.name == data["supplier_name"]), None)
        item = next((i for i in inventory_items if i.name == data["item_name"]), None)
        if supplier and item:
            existing = session.query(SupplierItem).filter_by(
                supplier_id=supplier.id, inventory_item_id=item.id
            ).first()
            if not existing:
                si = SupplierItem(supplier_id=supplier.id, inventory_item_id=item.id, price=data["price"])
                session.add(si)
                session.commit()
                print(f"🔗 {supplier.name} fournit {item.name} à {data['price']} €")
            else:
                print(f"↔️ Déjà lié : {supplier.name} -> {item.name}")


def seed_purchases(suppliers):
    """Crée quelques achats simulés avec robustesse."""
    purchases_data = [
        {"supplier_id": suppliers[0].id, "total_amount": 500.0},
        {"supplier_id": suppliers[0].id, "total_amount": 250.0},
    ]
    for data in purchases_data:
        purchase = session.query(Purchase).filter_by(**data).first()
        if not purchase:
            purchase = Purchase(**data)
            session.add(purchase)
            try:
                session.commit()
                supplier_name = purchase.supplier.name if purchase.supplier else f"ID {purchase.supplier_id}"
                print(f"💰 Achat ajouté : {supplier_name} - {purchase.total_amount:.2f} €")
            except SQLAlchemyError as e:
                session.rollback()
                print(f"❌ Erreur insertion achat ({data}): {e}")
        else:
            supplier_name = purchase.supplier.name if purchase.supplier else f"ID {purchase.supplier_id}"
            print(f"↔️ Achat déjà présent : {supplier_name} - {purchase.total_amount:.2f} €")


def seed_supplier_orders(suppliers):
    orders_data = [
        {"supplier_name": "Boucherie Rungis", "total_amount": 1000.0},
        {"supplier_name": "Poissonnerie Bretagne", "total_amount": 750.0},
    ]
    for data in orders_data:
        supplier = next((s for s in suppliers if s.name == data["supplier_name"]), None)
        if not supplier:
            continue
        existing = session.query(SupplierOrder).filter_by(
            supplier_id=supplier.id, total_amount=data["total_amount"]
        ).first()
        if not existing:
            order = SupplierOrder(supplier_id=supplier.id, total_amount=data["total_amount"])
            session.add(order)
            session.commit()
            print(f"📦 Commande fournisseur ajoutée : {supplier.name} - {data['total_amount']} €")
        else:
            print(f"↔️ Commande fournisseur déjà présente : {supplier.name} - {data['total_amount']} €")


def seed_ingredients():
    ingredients_data = [
        {"name": "Tomate", "unit": "kg", "cost": 2.5},
        {"name": "Mozzarella", "unit": "kg", "cost": 8.0},
        {"name": "Basilic", "unit": "g", "cost": 0.05},
        {"name": "Saumon", "unit": "kg", "cost": 20.0},
        {"name": "Riz", "unit": "kg", "cost": 1.8},
        {"name": "Avocat", "unit": "pièce", "cost": 1.2},
        {"name": "Mascarpone", "unit": "kg", "cost": 6.0},
        {"name": "Oeuf", "unit": "pièce", "cost": 0.3},
        {"name": "Café", "unit": "cl", "cost": 0.05},
        {"name": "Biscuits", "unit": "pièce", "cost": 0.2},
    ]
    objs = []
    for data in ingredients_data:
        ingr, created = get_or_create(session, Ingredient, **data)
        print(f"{'✅ Ajouté' if created else '↔️ Déjà présent'} : ingrédient {ingr.name}")
        objs.append(ingr)
    return objs


def seed_recipes(menu_items, ingredients):
    mapping = {
        "Pizza Margherita": [("Tomate", 0.2), ("Mozzarella", 0.1), ("Basilic", 0.005)],
        "Poke Bowl Saumon": [("Saumon", 0.15), ("Riz", 0.2), ("Avocat", 1)],
        "Tiramisu": [("Mascarpone", 0.25), ("Oeuf", 2), ("Café", 10), ("Biscuits", 4)],
    }
    for menu_name, recipe_data in mapping.items():
        menu_item = next((m for m in menu_items if m.name == menu_name), None)
        if not menu_item:
            continue
        recipe, _ = get_or_create(session, Recipe, name=f"Recette {menu_name}")
        if menu_item.recipe_id != recipe.id:
            menu_item.recipe_id = recipe.id
            session.commit()
        for ing_name, qty in recipe_data:
            ingr = next((i for i in ingredients if i.name == ing_name), None)
            if ingr:
                existing = session.query(RecipeIngredient).filter_by(
                    recipe_id=recipe.id, ingredient_id=ingr.id
                ).first()
                if not existing:
                    ri = RecipeIngredient(recipe_id=recipe.id, ingredient_id=ingr.id, quantity=qty)
                    session.add(ri)
                    session.commit()
                    print(f"📝 Recette {menu_name} + {ingr.name} ({qty} {ingr.unit})")


def seed_orders(customers, menu_items):
    jean = next((c for c in customers if c.name == "Jean Dupont"), None)
    pizza = next((m for m in menu_items if m.name == "Pizza Margherita"), None)
    tiramisu = next((m for m in menu_items if m.name == "Tiramisu"), None)
    if jean and pizza and tiramisu:
        order, created = get_or_create(
            session, Order,
            customer_id=jean.id,
            defaults={"total_amount": 31.0, "status": "completed"}
        )
        if created:
            oi1 = OrderItem(order_id=order.id, menu_item_id=pizza.id, quantity=2, total_price=25.0)
            oi2 = OrderItem(order_id=order.id, menu_item_id=tiramisu.id, quantity=1, total_price=6.0)
            session.add_all([oi1, oi2])
            session.commit()
            print(f"🛒 Commande ajoutée : {jean.name}")
        else:
            print(f"↔️ Commande déjà présente pour {jean.name}")


def seed_sales_forecasts(menu_items):
    today = date.today()
    horizons = [7, 15, 30]
    for mi in menu_items:
        for horizon in horizons:
            for d in range(horizon):
                forecast_date = today + timedelta(days=d + 1)
                predicted = round(random.uniform(5, 50), 1)
                existing = session.query(SalesForecast).filter_by(
                    date=forecast_date, menu_item_id=mi.id, horizon=horizon
                ).first()
                if not existing:
                    sf = SalesForecast(
                        date=forecast_date,
                        menu_item_id=mi.id,
                        horizon=horizon,
                        predicted_sales=predicted
                    )
                    session.add(sf)
                    session.commit()
                    print(f"📈 Prévision ajoutée : {mi.name} ({horizon}j) {forecast_date} = {predicted}")
                else:
                    print(f"↔️ Prévision déjà présente : {mi.name} {forecast_date} (h={horizon})")


# ==========================================================
# 📊 Vérification simple
# ==========================================================
def print_dashboard():
    print("\n📊 Vérification des ventes...")
    ventes = (
        session.query(Customer.name, MenuItem.name, OrderItem.quantity, OrderItem.total_price)
        .join(Order, Order.customer_id == Customer.id)
        .join(OrderItem, OrderItem.order_id == Order.id)
        .join(MenuItem, MenuItem.id == OrderItem.menu_item_id)
        .all()
    )
    for cust_name, menu_item, qty, total in ventes:
        print(f" - {cust_name} a commandé {qty} x {menu_item} = {total:.2f} €")


# ==========================================================
# 🚀 Main
# ==========================================================
if __name__ == "__main__":
    print("🚀 Lancement du seed idempotent Inpulse-AI clone...")

    try:
        suppliers = seed_suppliers()
        menu_items = seed_menu_items()
        customers = seed_customers()
        inventory_items = seed_inventory()
        seed_supplier_items(suppliers, inventory_items)
        seed_purchases(suppliers)
        seed_supplier_orders(suppliers)
        ingredients = seed_ingredients()
        seed_recipes(menu_items, ingredients)
        seed_orders(customers, menu_items)
        seed_sales_forecasts(menu_items)
        print_dashboard()
        print("\n🎉 Seed terminé sans doublons et avec prévisions générées !")
    except Exception as e:
        session.rollback()
        print(f"❌ Erreur critique durant le seed : {e}")
    finally:
        session.close()
