#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script pour s'assurer que toutes les tables ORM existent dans la base de données.
"""

import os
import sys

# Ajouter le répertoire backend au path
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
PROJECT_ROOT = os.path.abspath(os.path.join(BACKEND_DIR, ".."))

for path in (BACKEND_DIR, PROJECT_ROOT):
    if path not in sys.path:
        sys.path.insert(0, path)

from sqlalchemy import create_engine, inspect
from backend.db import Base
from backend import models  # Import tous les modèles

def create_all_tables(db_name: str = None):
    """Crée toutes les tables définies dans les modèles ORM."""
    # Si un nom de base est fourni, créer un engine spécifique
    if db_name:
        from backend.core.settings import Settings
        settings = Settings()
        # Construire l'URL en remplaçant seulement le dernier segment (le nom de la base)
        url_parts = settings.DATABASE_URL.rsplit('/', 1)
        db_url = url_parts[0] + '/' + db_name
        engine = create_engine(db_url, echo=False)
        print(f"🔧 Création de toutes les tables ORM dans la base '{db_name}'...")
        print(f"    URL: {db_url}")
    else:
        from backend.db import engine
        print("🔧 Création de toutes les tables ORM...")
    
    try:
        Base.metadata.create_all(bind=engine)
        print("✅ Toutes les tables ont été créées/vérifiées avec succès!")
        
        # Lister les tables créées
        inspector = inspect(engine)
        tables = inspector.get_table_names()
        print(f"📋 {len(tables)} tables dans la base:")
        for table in sorted(tables):
            print(f"   - {table}")
            
    except Exception as e:
        print(f"❌ Erreur lors de la création des tables: {e}")
        sys.exit(1)

if __name__ == "__main__":
    db_name = sys.argv[1] if len(sys.argv) > 1 else None
    create_all_tables(db_name)
