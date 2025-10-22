from sqlalchemy import text

def test_insert_menu_item_rollback(db_session):
    # Insertion temporaire
    db_session.execute(text("""
        INSERT INTO menu_items (name, category, selling_price, cost_price)
        VALUES ('Produit Test', 'Divers', 10.0, 5.0)
    """))
    result = db_session.execute(text("""
        SELECT COUNT(*) FROM menu_items WHERE name = 'Produit Test'
    """)).scalar()
    assert result == 1

    # Fin du test -> rollback automatique
