#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script pour créer les données de base nécessaires aux tests :
- Store avec id=1
- MenuItem avec id=1
"""

import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
PROJECT_ROOT = os.path.abspath(os.path.join(BACKEND_DIR, ".."))

for path in (BACKEND_DIR, PROJECT_ROOT):
    if path not in sys.path:
        sys.path.insert(0, path)

from backend.db import SessionLocal
from backend.models.store import Store
from backend.models.menu_item import MenuItem
from backend.models.supplier import Supplier

def create_base_data():
    """Crée les données de base pour les tests."""
    session = SessionLocal()
    
    try:
        # Vérifier/Créer Store id=1
        store = session.query(Store).filter(Store.id == 1).first()
        if not store:
            print("📍 Création du Store id=1...")
            store = Store(
                id=1,
                name="Store Test",
                code="TEST001",
                address="123 Test Street",
                city="Paris",
                postal_code="75001",
                is_active=True
            )
            session.add(store)
            session.flush()
            print(f"✅ Store créé : {store.name} (id={store.id})")
        else:
            print(f"✓ Store id=1 existe déjà : {store.name}")
        
        # Vérifier/Créer Supplier id=1 (requis pour MenuItem)
        supplier = session.query(Supplier).filter(Supplier.id == 1).first()
        if not supplier:
            print("🏭 Création du Supplier id=1...")
            supplier = Supplier(
                id=1,
                name="Supplier Test",
                email="test@supplier.com"
            )
            session.add(supplier)
            session.flush()
            print(f"✅ Supplier créé : {supplier.name} (id={supplier.id})")
        else:
            print(f"✓ Supplier id=1 existe déjà : {supplier.name}")
        
        # Vérifier/Créer MenuItem id=1
        menu_item = session.query(MenuItem).filter(MenuItem.id == 1).first()
        if not menu_item:
            print("🍔 Création du MenuItem id=1...")
            menu_item = MenuItem(
                id=1,
                name="Burger Test",
                category="Test",
                selling_price=10.0,
                cost_price=5.0,
                supplier_id=1,
                is_active=True
            )
            session.add(menu_item)
            session.flush()
            print(f"✅ MenuItem créé : {menu_item.name} (id={menu_item.id})")
        else:
            print(f"✓ MenuItem id=1 existe déjà : {menu_item.name}")
        
        session.commit()
        print("\n✅ Toutes les données de base sont prêtes!")
        
    except Exception as e:
        session.rollback()
        print(f"❌ Erreur : {e}")
        sys.exit(1)
    finally:
        session.close()

if __name__ == "__main__":
    create_base_data()
