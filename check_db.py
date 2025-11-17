#!/usr/bin/env python3
from backend.db import Base, engine
from sqlalchemy import text

print("🔍 Vérification de l'état de la base de données...")

try:
    # Test de connexion
    with engine.connect() as conn:
        result = conn.execute(text('SHOW TABLES'))
        tables = [row[0] for row in result]
        print(f"📊 Tables existantes ({len(tables)}): {sorted(tables)}")
        
    # Création des tables manquantes
    print("🛠️ Création des tables manquantes...")
    Base.metadata.create_all(engine)
    
    # Vérification après création
    with engine.connect() as conn:
        result = conn.execute(text('SHOW TABLES'))
        tables = [row[0] for row in result]
        print(f"✅ Tables après création ({len(tables)}): {sorted(tables)}")
        
except Exception as e:
    print(f"❌ Erreur: {e}")
    import traceback
    traceback.print_exc()