# analysis/explore.py
from sqlalchemy import text
from database import engine
import pandas as pd

print("✅ Connexion OK")

with engine.connect() as conn:
    # Compteurs simples
    total_ti = conn.execute(text("SELECT COUNT(*) AS c FROM ti_orders")).scalar_one()
    total_osp = conn.execute(text("SELECT COUNT(*) AS c FROM osp_ospos_sales")).scalar_one()
    print(f"🔢 ti_orders: {total_ti} | osp_ospos_sales: {total_osp}")

    # échantillon TastyIgniter
    q_ti = text("""
        SELECT order_id, customer_id, order_type, order_date, order_time, order_total
        FROM ti_orders
        ORDER BY order_date DESC, order_time DESC
        LIMIT 5
    """)
    df_ti = pd.read_sql(q_ti, conn)
    print("\n=== 5 dernières commandes TI ===")
    print(df_ti)

    # échantillon OpenSourcePOS
    q_osp = text("""
        SELECT osp_sale_id, osp_customer_id, osp_employee_id, osp_sale_time, osp_invoice_number
        FROM osp_ospos_sales
        ORDER BY osp_sale_time DESC
        LIMIT 5
    """)
    df_osp = pd.read_sql(q_osp, conn)
    print("\n=== 5 dernières ventes OSP ===")
    print(df_osp)

