#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Script temporaire pour ajouter la colonne reference à stock_movements"""

from sqlalchemy import text, inspect
from backend.db import engine

def main():
    with engine.connect() as conn:
        # Vérifier si la colonne existe
        inspector = inspect(engine)
        columns = [col['name'] for col in inspector.get_columns('stock_movements')]
        
        print(f"Colonnes actuelles dans stock_movements: {sorted(columns)}")
        
        if 'reference' not in columns:
            print("❌ Colonne 'reference' manquante, ajout en cours...")
            conn.execute(text("""
                ALTER TABLE stock_movements 
                ADD COLUMN reference VARCHAR(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL 
                COMMENT 'Référence du mouvement (bon de livraison, etc.)' 
                AFTER quantity
            """))
            conn.commit()
            print("✅ Colonne 'reference' ajoutée avec succès")
        else:
            print("✅ Colonne 'reference' déjà présente")

if __name__ == "__main__":
    main()
