import os
import mysql.connector
import subprocess

# --- CONFIG BDD ---
DB_USER = "inpulse_app"
DB_PASS = "NewStrongDBPass!"
DB_HOST = "localhost"
DB_NAME = "inpulse"


# --- 1. Supprimer la table alembic_version ---
def drop_alembic_version():
    try:
        conn = mysql.connector.connect(
            user=DB_USER, password=DB_PASS, host=DB_HOST, database=DB_NAME
        )
        cursor = conn.cursor()
        cursor.execute("DROP TABLE IF EXISTS alembic_version;")
        conn.commit()
        cursor.close()
        conn.close()
        print("✅ Table alembic_version supprimée")
    except Exception as e:
        print(f"⚠️ Impossible de supprimer alembic_version : {e}")


# --- 2. Supprimer toutes les tables ---
def drop_all_tables():
    try:
        conn = mysql.connector.connect(
            user=DB_USER, password=DB_PASS, host=DB_HOST, database=DB_NAME
        )
        cursor = conn.cursor()
        cursor.execute("SET FOREIGN_KEY_CHECKS = 0;")
        cursor.execute("SHOW TABLES;")
        tables = cursor.fetchall()
        for (table,) in tables:
            cursor.execute(f"DROP TABLE IF EXISTS {table};")
            print(f"🗑️ Table supprimée : {table}")
        cursor.execute("SET FOREIGN_KEY_CHECKS = 1;")
        conn.commit()
        cursor.close()
        conn.close()
        print("✅ Toutes les tables supprimées (purge totale)")
    except Exception as e:
        print(f"⚠️ Erreur lors de la purge : {e}")


# --- 3. Supprimer les fichiers de migration ---
def clear_alembic_versions():
    versions_dir = os.path.join(os.path.dirname(__file__), "alembic", "versions")
    if os.path.exists(versions_dir):
        for f in os.listdir(versions_dir):
            file_path = os.path.join(versions_dir, f)
            if os.path.isfile(file_path):
                os.remove(file_path)
        print("✅ Dossier alembic/versions vidé")


# --- 4. Générer et appliquer une migration clean ---
def regenerate_migrations():
    print("⚙️ Génération de la migration 'init clean schema'...")
    subprocess.run(["alembic", "revision", "--autogenerate", "-m", "init clean schema"])
    print("⚙️ Application de la migration...")
    subprocess.run(["alembic", "upgrade", "head"])
    print("🎉 Schéma de base appliqué avec succès !")


# --- 5. Seeding des données ---
def seed_data():
    try:
        conn = mysql.connector.connect(
            user=DB_USER, password=DB_PASS, host=DB_HOST, database=DB_NAME
        )
        cursor = conn.cursor()

        # --- Fournisseurs ---
        cursor.execute("""
        INSERT INTO suppliers (name, contact_email)
        VALUES 
            ('Metro', 'contact@metro.fr'),
            ('Transgourmet', 'contact@transgourmet.fr'),
            ('Pomona', 'contact@pomona.fr')
        ON DUPLICATE KEY UPDATE name = VALUES(name);
        """)

        # --- Ingrédients ---
        cursor.execute("""
        INSERT INTO ingredients (name, unit, unit_price)
        VALUES
            ('Tomate', 'kg', 2.50),
            ('Mozzarella', 'kg', 6.00),
            ('Pâtes', 'kg', 1.20),
            ('Poulet', 'kg', 7.50),
            ('Basilic', 'botte', 1.00)
        ON DUPLICATE KEY UPDATE name = VALUES(name);
        """)

        # --- Inventaire ---
        cursor.execute("""
        INSERT INTO inventory (ingredient_id, quantity, last_updated)
        VALUES
            (1, 50, NOW()),
            (2, 20, NOW()),
            (3, 100, NOW()),
            (4, 30, NOW()),
            (5, 15, NOW())
        ON DUPLICATE KEY UPDATE quantity = VALUES(quantity);
        """)

        # --- Prévisions de ventes ---
        cursor.execute("""
        INSERT INTO forecast_sales (menu_item, forecast_date, forecast_quantity, created_at)
        VALUES
            ('Pizza Margherita', CURDATE(), 120, NOW()),
            ('Pâtes Bolognaise', CURDATE(), 80, NOW()),
            ('Poulet Basquaise', CURDATE(), 60, NOW())
        ON DUPLICATE KEY UPDATE forecast_quantity = VALUES(forecast_quantity);
        """)

        # --- Commandes (Orders) ---
        cursor.execute("""
        INSERT INTO orders (order_date, customer_name, total_amount)
        VALUES
            (NOW(), 'Client A', 25.00),
            (NOW(), 'Client B', 18.50),
            (NOW(), 'Client C', 12.00)
        """)
        conn.commit()

        # Récupérer les IDs des commandes créées
        cursor.execute("SELECT id FROM orders ORDER BY id DESC LIMIT 3;")
        orders = [row[0] for row in cursor.fetchall()]

        if len(orders) >= 3:
            # --- Items des commandes ---
            cursor.execute(f"""
            INSERT INTO order_items (order_id, menu_item, quantity, price)
            VALUES
                ({orders[2]}, 'Pizza Margherita', 2, 12.50),
                ({orders[1]}, 'Pâtes Bolognaise', 1, 8.50),
                ({orders[0]}, 'Poulet Basquaise', 1, 12.00),
                ({orders[0]}, 'Tiramisu', 1, 6.50)
            """)

        # --- Recettes (liens menu_items -> ingrédients) ---
        cursor.execute("""
        INSERT INTO recipe (menu_item, ingredient_id, quantity)
        VALUES
            ('Pizza Margherita', 1, 0.20),  -- tomate
            ('Pizza Margherita', 2, 0.15),  -- mozzarella
            ('Pizza Margherita', 5, 0.05),  -- basilic

            ('Pâtes Bolognaise', 3, 0.12),  -- pâtes
            ('Pâtes Bolognaise', 1, 0.15),  -- tomate
            ('Pâtes Bolognaise', 4, 0.10),  -- poulet

            ('Poulet Basquaise', 4, 0.25),  -- poulet
            ('Poulet Basquaise', 1, 0.15),  -- tomate
            ('Poulet Basquaise', 5, 0.05)   -- basilic
        ON DUPLICATE KEY UPDATE quantity = VALUES(quantity);
        """)

        conn.commit()
        cursor.close()
        conn.close()
        print("🌱 Seeding terminé avec succès (fournisseurs + ingrédients + inventaire + forecast + commandes + recettes)")

    except Exception as e:
        print(f"⚠️ Erreur lors du seeding : {e}")


# --- MAIN ---
if __name__ == "__main__":
    print("=== 🔄 Reset Alembic ===")
    choice = input(
        "Voulez-vous une purge TOTALE de la base (supprimer toutes les tables) ? (yes/no) : "
    ).strip().lower()

    drop_alembic_version()
    clear_alembic_versions()

    if choice in ("yes", "y"):
        drop_all_tables()

    regenerate_migrations()
    seed_data()
    print("✅ Reset + migrations + seeding OK")
