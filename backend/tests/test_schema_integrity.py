"""
Vérifie que toutes les tables clés de l'application Inpulse-AI Clone
sont bien présentes dans la base de données active.
"""

from sqlalchemy import inspect


def test_core_tables_exist(db_engine):
    inspector = inspect(db_engine)
    tables = inspector.get_table_names()

    expected_tables = [
        "users",
        "suppliers",
        "supplier_orders",
        "supplier_items",
        "purchases",
        "inventory_items",
        "menu_items",
        "ingredients",
        "recipes",
        "sales_forecasts",
        "forecast_details",
        "orders",
        "order_items",
    ]

    missing = [t for t in expected_tables if t not in tables]
    assert not missing, f"❌ Tables manquantes : {missing}"

    print(f"✅ {len(expected_tables) - len(missing)} tables sur {len(expected_tables)} détectées.")
