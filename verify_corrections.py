#!/usr/bin/env python3
"""
Vérification des corrections SQL appliquées
"""
import pymysql
import sys

def check_corrections():
    try:
        conn = pymysql.connect(
            host='localhost',
            user='inpulse',
            password='SuperMotDePasseAI2025!',
            database='inpulse',
            charset='utf8mb4'
        )
        cursor = conn.cursor()
        
        print("📊 Vérification base inpulse...")
        
        # 1. Sales forecasts avec NULL FK
        cursor.execute("""
            SELECT COUNT(*) FROM sales_forecasts 
            WHERE menu_item_id IS NULL OR store_id IS NULL
        """)
        null_fk_count = cursor.fetchone()[0]
        print(f"   ❌ Sales forecasts avec NULL FK: {null_fk_count} (attendu: 0)")
        
        # 2. stores.code nullable
        cursor.execute("""
            SELECT IS_NULLABLE FROM INFORMATION_SCHEMA.COLUMNS 
            WHERE TABLE_SCHEMA='inpulse' AND TABLE_NAME='stores' AND COLUMN_NAME='code'
        """)
        is_nullable = cursor.fetchone()[0]
        print(f"   {'✅' if is_nullable == 'YES' else '❌'} stores.code nullable: {is_nullable}")
        
        conn.close()
        
        # Base inpulse_test
        conn = pymysql.connect(
            host='localhost',
            user='inpulse',
            password='SuperMotDePasseAI2025!',
            database='inpulse_test',
            charset='utf8mb4'
        )
        cursor = conn.cursor()
        
        print("\n📊 Vérification base inpulse_test...")
        
        # 3. stores.code nullable
        cursor.execute("""
            SELECT IS_NULLABLE FROM INFORMATION_SCHEMA.COLUMNS 
            WHERE TABLE_SCHEMA='inpulse_test' AND TABLE_NAME='stores' AND COLUMN_NAME='code'
        """)
        is_nullable = cursor.fetchone()[0]
        print(f"   {'✅' if is_nullable == 'YES' else '❌'} stores.code nullable: {is_nullable}")
        
        # 4. pipeline_runs existe
        cursor.execute("SHOW TABLES LIKE 'pipeline_runs'")
        has_pipeline_runs = cursor.fetchone() is not None
        print(f"   {'✅' if has_pipeline_runs else '❌'} pipeline_runs table exists: {has_pipeline_runs}")
        
        # 5-7. Vues customer_orders
        views = ['view_customer_orders_summary', 'view_customer_orders_by_store', 'view_customer_orders_by_item']
        for view in views:
            cursor.execute(f"SHOW FULL TABLES WHERE Table_type = 'VIEW' AND Tables_in_inpulse_test = '{view}'")
            exists = cursor.fetchone() is not None
            print(f"   {'✅' if exists else '❌'} {view}: {exists}")
        
        # Vérifier les colonnes de view_customer_orders_summary
        if True:  # On vérifie quand même
            cursor.execute("DESCRIBE view_customer_orders_summary")
            columns = [row[0] for row in cursor.fetchall()]
            expected = ['total_orders', 'total_customers', 'total_revenue', 'avg_order_value', 'first_order_date', 'last_order_date']
            print(f"\n   Colonnes view_customer_orders_summary: {columns}")
            missing = set(expected) - set(columns)
            if missing:
                print(f"   ❌ Colonnes manquantes: {missing}")
            else:
                print(f"   ✅ Toutes les colonnes attendues présentes")
        
        conn.close()
        return null_fk_count == 0 and has_pipeline_runs
        
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return False

if __name__ == "__main__":
    success = check_corrections()
    sys.exit(0 if success else 1)
