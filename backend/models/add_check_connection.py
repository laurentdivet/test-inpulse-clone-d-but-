#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script pour ajouter la fonction check_connection dans backend/db.py
"""

import os
import sys

DB_FILE = os.path.join(os.path.dirname(__file__), "..", "db.py")

CHECK_CONNECTION_CODE = '''

def check_connection(engine) -> bool:
    """
    Vérifie la connexion à la base de données.
    
    Args:
        engine: Instance SQLAlchemy Engine
        
    Returns:
        bool: True si la connexion fonctionne, False sinon
    """
    from sqlalchemy import text
    from sqlalchemy.exc import OperationalError
    import logging
    
    logger = logging.getLogger(__name__)
    
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
            logger.info("✅ Connexion à la base de données OK")
            return True
    except OperationalError as e:
        logger.error(f"❌ Erreur de connexion à la base de données : {e}")
        return False
    except Exception as e:
        logger.error(f"❌ Erreur inattendue lors de la vérification de la connexion : {e}")
        return False
'''

def add_check_connection():
    """Ajoute la fonction check_connection au fichier db.py s'il existe."""
    
    if not os.path.exists(DB_FILE):
        print(f"❌ Fichier non trouvé : {DB_FILE}")
        print(f"   Chemin absolu attendu : {os.path.abspath(DB_FILE)}")
        return False
    
    # Lire le contenu actuel
    with open(DB_FILE, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Vérifier si check_connection existe déjà
    if 'def check_connection' in content:
        print("✅ La fonction check_connection existe déjà dans db.py")
        return True
    
    # Ajouter la fonction à la fin du fichier
    with open(DB_FILE, 'a', encoding='utf-8') as f:
        f.write(CHECK_CONNECTION_CODE)
    
    print(f"✅ Fonction check_connection ajoutée à {DB_FILE}")
    
    # Vérifier si __all__ existe et l'avertir
    if '__all__' in content and 'check_connection' not in content:
        print("\n⚠️  IMPORTANT : Ajouter 'check_connection' à __all__ manuellement :")
        print('   __all__ = [..., "check_connection"]')
    
    return True


if __name__ == "__main__":
    success = add_check_connection()
    sys.exit(0 if success else 1)
