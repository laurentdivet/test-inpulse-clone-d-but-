import os
from sqlalchemy.orm import sessionmaker
from sqlalchemy.sql import func
from database import Base, engine, SessionLocal
from models import (
    Supplier, MenuItem, Customer, InventoryItem,
    Purchase, Ingredient, Recipe, SupplierOrder,
    Order, OrderItem
)

# === Création des tables si elles n'existent pas ===
Base.metadata.create_all(engine)

# Session
session = SessionLocal()

# === Fonction utilitaire ===
def get_or_create(session, model, defaults=None, **kwargs):
    """Crée un enregistrement si non existant (idempotent)."""
    instance = session.query(model).filter_by(**kwargs).first()
    if instance:
        return instance, False
    else:
        params = dict(kwargs)
        if defaults:
            params.update(defaults)
        instance = model(**params)
        session.add(instance)
        session.commit()
        return instance, True

# === Seeds ===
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
    for data in inventory_data:
        inv, created = get_or_create(session, InventoryItem, **data)
        print(f"{'✅ Ajouté' if created else '↔️ Déjà présent'} : {inv.name}")
    return session.query(InventoryItem).all()

def seed_purchases(suppliers):
    if not suppliers:
        print("⚠️ Aucun fournisseur trouvé pour créer des achats.")
        return
    purchases_data = [
        {"supplier_id": suppliers[0].id, "amount": 500.0},
        {"supplier_id": suppliers[0].id, "amount": 250.0},
    ]
    for data in purchases_data:
        purchase = session.query(Purchase).filter_by(**data).first()
        if not purchase:
            purchase = Purchase(**data)
            session.add(purchase)
            session.commit()
            print(f"💰 Achat ajouté : {purchase.supplier.name} - {purchase.amount} €")
        else:
            print(f"↔️ Achat déjà présent : {purchase.supplier.name} - {purchase.amount} €")

def seed_supplier_orders(suppliers):
    if not suppliers:
        print("⚠️ Aucun fournisseur trouvé pour créer des commandes fournisseurs.")
        return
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
        {"name": "Tomate", "unit": "kg", "unit_cost": 2.5},
        {"name": "Mozzarella", "unit": "kg", "unit_cost": 8.0},
        {"name": "Basilic", "unit": "g", "unit_cost": 0.05},
        {"name": "Saumon", "unit": "kg", "unit_cost": 20.0},
        {"name": "Riz", "unit": "kg", "unit_cost": 1.8},
        {"name": "Avocat", "unit": "pièce", "unit_cost": 1.2},
        {"name": "Mascarpone", "unit": "kg", "unit_cost": 6.0},
        {"name": "Oeuf", "unit": "pièce", "unit_cost": 0.3},
        {"name": "Café", "unit": "cl", "unit_cost": 0.05},
        {"name": "Biscuits", "unit": "pièce", "unit_cost": 0.2},
    ]
    created_objs = []
    for data in ingredients_data:
        ingr, created = get_or_create(session, Ingredient, **data)
        print(f"{'✅ Ajouté' if created else '↔️ Déjà présent'} : ingrédient {ingr.name}")
        created_objs.append(ingr)
    return created_objs

def seed_recipes(menu_items, ingredients):
    recipes_to_seed = {
        "Pizza Margherita": [
            {"ingredient": "Tomate", "quantity": 0.2},
            {"ingredient": "Mozzarella", "quantity": 0.1},
            {"ingredient": "Basilic", "quantity": 0.005},
        ],
        "Poke Bowl Saumon": [
            {"ingredient": "Saumon", "quantity": 0.15},
            {"ingredient": "Riz", "quantity": 0.2},
            {"ingredient": "Avocat", "quantity": 1},
        ],
        "Tiramisu": [
            {"ingredient": "Mascarpone", "quantity": 0.25},
            {"ingredient": "Oeuf", "quantity": 2},
            {"ingredient": "Café", "quantity": 10},
            {"ingredient": "Biscuits", "quantity": 4},
        ]
    }
    for menu_name, recipe_data in recipes_to_seed.items():
        menu_item = next((m for m in menu_items if m.name == menu_name), None)
        if not menu_item:
            continue
        for r in recipe_data:
            ingr = next((i for i in ingredients if i.name == r["ingredient"]), None)
            if not ingr:
                continue
            instance = session.query(Recipe).filter_by(
                menu_item_id=menu_item.id,
                ingredient_id=ingr.id
            ).first()
            if not instance:
                recipe = Recipe(menu_item_id=menu_item.id, ingredient_id=ingr.id, quantity=r["quantity"])
                session.add(recipe)
                session.commit()
                print(f"📝 Recette ajoutée : {menu_item.name} -> {ingr.name} ({r['quantity']} {ingr.unit})")

def seed_orders(customers, menu_items):
    """Exemple de commandes clients"""
    if not customers or not menu_items:
        return
    jean = next((c for c in customers if c.name == "Jean Dupont"), None)
    pizza = next((m for m in menu_items if m.name == "Pizza Margherita"), None)
    tiramisu = next((m for m in menu_items if m.name == "Tiramisu"), None)

    if jean and pizza and tiramisu:
        order = Order(customer_id=jean.id, status="completed")
        session.add(order)
        session.commit()

        oi1 = OrderItem(order_id=order.id, menu_item_id=pizza.id, quantity=2, total_price=25.0)
        oi2 = OrderItem(order_id=order.id, menu_item_id=tiramisu.id, quantity=1, total_price=6.0)

        session.add_all([oi1, oi2])
        session.commit()
        print(f"🛒 Commande ajoutée pour {jean.name} : 2x {pizza.name}, 1x {tiramisu.name}")

# === Mini-dashboard ===
def print_dashboard():
    print("\n📊 Vérification des données en base...")

    # Ventes clients (détail)
    results = (
        session.query(Customer.name, MenuItem.name, OrderItem.quantity, OrderItem.total_price)
        .join(Order, Order.customer_id == Customer.id)
        .join(OrderItem, OrderItem.order_id == Order.id)
        .join(MenuItem, MenuItem.id == OrderItem.menu_item_id)
        .all()
    )
    print("\n=== Ventes clients (détail) ===")
    for cust_name, menu_item, qty, total in results:
        print(f" - {cust_name} a commandé {qty} x {menu_item} = {total:.2f} €")

    # Résumé des ventes par plat
    results = (
        session.query(
            MenuItem.name,
            func.sum(OrderItem.quantity).label("total_qty"),
            func.sum(OrderItem.total_price).label("total_sales")
        )
        .join(OrderItem, OrderItem.menu_item_id == MenuItem.id)
        .group_by(MenuItem.name)
        .all()
    )
    print("\n=== Ventes clients (résumé par plat) ===")
    for menu_item, total_qty, total_sales in results:
        print(f" - {menu_item} : {int(total_qty)} vendus | {total_sales:.2f} € CA")

    # Fournisseurs & achats
    results = (
        session.query(Supplier.name, Purchase.amount)
        .join(Purchase, Supplier.id == Purchase.supplier_id)
        .all()
    )
    print("\n=== Fournisseurs & Achats ===")
    for supplier_name, amount in results:
        print(f" - {supplier_name} : {amount} €")

    # Commandes fournisseurs
    results = session.query(SupplierOrder).all()
    print("\n=== Commandes Fournisseurs ===")
    for order in results:
        print(f" - {order.supplier.name} : {order.total_amount} € le {order.created_at}")

# === Main ===
if __name__ == "__main__":
    print("🚀 Lancement du seed idempotent Inpulse-AI clone...")

    suppliers = seed_suppliers()
    menu_items = seed_menu_items()
    customers = seed_customers()
    seed_inventory()
    seed_purchases(suppliers)
    seed_supplier_orders(suppliers)
    ingredients = seed_ingredients()
    seed_recipes(menu_items, ingredients)
    seed_orders(customers, menu_items)  # ✅ nouvelle seed commandes clients

    print_dashboard()
    print("\n🎉 Seeds terminés sans doublons !")
