# insert_fake_sales.py
import os
import random
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError

# Charger les variables d’environnement
load_dotenv(dotenv_path=".env")
database_url = os.getenv("DATABASE_URL")

if not database_url:
    print("❌ ERREUR : DATABASE_URL n’est pas défini")
    exit(1)

engine = create_engine(database_url)

with engine.begin() as conn:
    try:
        # ------------------------------
        # 1) Partie TastyIgniter
        # ------------------------------
        customer = conn.execute(text("""
            SELECT customer_id FROM ti_customers WHERE email='fake_sale@example.com'
        """)).fetchone()

        if customer:
            customer_id = customer.customer_id
            print(f"👤 Client TI utilisé ID {customer_id}")
        else:
            result = conn.execute(text("""
                INSERT INTO ti_customers 
                (first_name, last_name, email, telephone, customer_group_id, created_at, status, updated_at, last_location_area)
                VALUES ('Fake', 'Customer', 'fake_sale@example.com', '+33123456789', 1, NOW(), 1, NOW(), 'N/A')
            """))
            customer_id = result.lastrowid
            print(f"👤 Nouveau client TI créé ID {customer_id}")

        order_total = round(random.uniform(10, 50), 2)
        cart_json = '{"items":[{"name":"Pizza Margherita","qty":2,"price":14.99}]}'

        result = conn.execute(text("""
            INSERT INTO ti_orders
            (customer_id, first_name, last_name, email, telephone,
             location_id, cart, total_items, payment, order_type,
             created_at, updated_at, order_time, order_date, order_total,
             status_id, ip_address, user_agent, order_time_is_asap)
            VALUES
            (:customer_id, 'Fake', 'Customer', 'fake_sale@example.com', '+33123456789',
             1, :cart, 2, 'card', 'delivery',
             NOW(), NOW(), CURTIME(), CURDATE(), :total,
             1, '127.0.0.1', 'FakeUserAgent/1.0', 1)
        """), {"customer_id": customer_id, "cart": cart_json, "total": order_total})

        ti_order_id = result.lastrowid
        print(f"🧾 Commande TI créée ID {ti_order_id}")

        conn.execute(text("""
            INSERT INTO sales_fact (order_id, source_system, customer_id, menu_item, quantity, total, order_date, is_fake)
            VALUES (:order_id, 'TI', :customer_id, 'Pizza Margherita', 2, :total, NOW(), 1)
        """), {"order_id": ti_order_id, "customer_id": customer_id, "total": order_total})

        print("📊 Commande TI insérée dans sales_fact ✅ (is_fake=1)")

        # ------------------------------
        # 2) Partie OSPOS
        # ------------------------------

        # Création d'une vente OSPOS
        result = conn.execute(text("""
            INSERT INTO osp2_ospos_sales 
            (osp2_sale_time, osp2_customer_id, osp2_employee_id, osp2_comment,
             osp2_invoice_number, osp2_dinner_table_id, osp2_quote_number, 
             osp2_sale_status, osp2_work_order_number, osp2_sale_type)
            VALUES (NOW(), NULL, 1, 'Vente factice', NULL, NULL, NULL, 0, NULL, 0)
        """))

        sale_id = result.lastrowid
        print(f"🧾 Vente OSPOS créée ID {sale_id}")

        # Choisir aléatoirement un produit existant (Fake Burger ou Fake Pizza)
        item = conn.execute(text("""
            SELECT osp2_item_id, osp2_name, osp2_unit_price, osp2_cost_price
            FROM osp2_ospos_items
            ORDER BY RAND()
            LIMIT 1
        """)).fetchone()

        if not item:
            raise Exception("❌ Aucun produit disponible dans osp2_ospos_items. Ajoute Fake Burger et Fake Pizza d'abord !")

        quantity = random.randint(1, 5)
        total_price = round(quantity * float(item.osp2_unit_price), 2)

        # Insertion d'un article lié à la vente OSPOS
        conn.execute(text("""
            INSERT INTO osp2_ospos_sales_items
            (osp2_sale_id, osp2_item_id, osp2_line, osp2_quantity_purchased, 
             osp2_item_cost_price, osp2_item_unit_price, osp2_discount, 
             osp2_discount_type, osp2_item_location, osp2_print_option)
            VALUES (:sale_id, :item_id, 1, :qty, :cost, :price, 0.00, 0, 1, 0)
        """), {
            "sale_id": sale_id,
            "item_id": item.osp2_item_id,
            "qty": quantity,
            "cost": float(item.osp2_cost_price),
            "price": float(item.osp2_unit_price)
        })

        # Mise à jour dans sales_fact
        conn.execute(text("""
            INSERT INTO sales_fact (order_id, source_system, customer_id, menu_item, quantity, total, order_date, is_fake)
            VALUES (:order_id, 'OSPOS', NULL, :menu_item, :qty, :total, NOW(), 1)
        """), {"order_id": sale_id, "menu_item": item.osp2_name, "qty": quantity, "total": total_price})

        print(f"📊 Vente OSPOS insérée dans sales_fact ✅ (is_fake=1) — {quantity}x {item.osp2_name}")

        # ------------------------------
        # 3) Vérification finale
        # ------------------------------
        print("\n📊 Dernières ventes dans sales_fact :")
        rows = conn.execute(text("""
            SELECT id, order_id, source_system, customer_id, menu_item, quantity, total, order_date, is_fake
            FROM sales_fact
            ORDER BY id DESC
            LIMIT 5
        """)).fetchall()

        for r in rows:
            print(dict(r._mapping))

        print("\n🎉 Insertion de ventes factices terminée avec succès !")

    except SQLAlchemyError as e:
        print("❌ Erreur :", e)
