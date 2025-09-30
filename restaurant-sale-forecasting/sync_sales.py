# sync_sales.py
import os
import json
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

# Charger les variables d'environnement
load_dotenv(dotenv_path=".env")
database_url = os.getenv("DATABASE_URL")

if not database_url:
    print("❌ ERREUR : DATABASE_URL n'est pas défini")
    exit(1)

engine = create_engine(database_url)

with engine.begin() as conn:
    # -----------------------
    # Synchronisation TI
    # -----------------------
    print("\n🔄 Synchronisation des ventes TastyIgniter...")
    ti_orders = conn.execute(text("""
        SELECT order_id, customer_id, cart, order_total, created_at
        FROM ti_orders
    """)).fetchall()

    count_ti = 0
    for order in ti_orders:
        # Extraire un produit depuis le JSON du champ cart
        try:
            cart = json.loads(order.cart)
            if "items" in cart and len(cart["items"]) > 0:
                menu_item = cart["items"][0]["name"]
                qty = cart["items"][0]["qty"]
            else:
                menu_item, qty = None, 1
        except Exception:
            menu_item, qty = None, 1

        # Insérer dans sales_fact
        conn.execute(text("""
            INSERT INTO sales_fact (order_id, source_system, customer_id, menu_item, quantity, total, order_date, is_fake)
            VALUES (:order_id, 'TI', :customer_id, :menu_item, :qty, :total, :date, 0)
            ON DUPLICATE KEY UPDATE total=:total
        """), {
            "order_id": order.order_id,
            "customer_id": order.customer_id,
            "menu_item": menu_item,
            "qty": qty,
            "total": order.order_total,
            "date": order.created_at
        })
        count_ti += 1

    print(f"✅ {count_ti} ventes TI synchronisées")

    # -----------------------
    # Synchronisation OSPOS
    # -----------------------
    print("🔄 Synchronisation des ventes OSPOS...")
    osp_orders = conn.execute(text("""
        SELECT s.osp2_sale_id, s.osp2_sale_time, 
               i.osp2_name, si.osp2_quantity_purchased, si.osp2_item_unit_price
        FROM osp2_ospos_sales s
        JOIN osp2_ospos_sales_items si ON s.osp2_sale_id = si.osp2_sale_id
        JOIN osp2_ospos_items i ON si.osp2_item_id = i.osp2_item_id
    """)).fetchall()

    count_osp = 0
    for order in osp_orders:
        total = float(order.osp2_quantity_purchased) * float(order.osp2_item_unit_price)
        if total <= 0:
            continue  # On ignore les ventes sans valeur

        conn.execute(text("""
            INSERT INTO sales_fact (order_id, source_system, customer_id, menu_item, quantity, total, order_date, is_fake)
            VALUES (:order_id, 'OSPOS', NULL, :menu_item, :qty, :total, :date, 0)
            ON DUPLICATE KEY UPDATE total=:total
        """), {
            "order_id": order.osp2_sale_id,
            "menu_item": order.osp2_name,
            "qty": order.osp2_quantity_purchased,
            "total": total,
            "date": order.osp2_sale_time
        })
        count_osp += 1

    print(f"✅ {count_osp} ventes OSPOS synchronisées")

    print("🎉 Synchronisation terminée avec succès")
    # ------------------------------
    # Nettoyage post-synchronisation
    # ------------------------------
    deleted = conn.execute(text("""
        DELETE FROM sales_fact
        WHERE menu_item IS NULL OR total = 0
    """))
    if deleted.rowcount > 0:
        print(f"🧹 Nettoyage : {deleted.rowcount} lignes invalides supprimées de sales_fact")
