#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🔧 CORRECTIF : Fonction check_connection manquante
------------------------------------------------------------
À ajouter dans backend/db.py ou backend/core/database.py
============================================================
"""

from sqlalchemy import text
from sqlalchemy.exc import OperationalError
import logging

logger = logging.getLogger(__name__)


def check_connection(engine) -> bool:
    """
    Vérifie la connexion à la base de données.
    
    Args:
        engine: Instance SQLAlchemy Engine
        
    Returns:
        bool: True si la connexion fonctionne, False sinon
    """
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


# ============================================================
# INSTRUCTIONS D'INTÉGRATION
# ============================================================
"""
1. Copier la fonction check_connection() ci-dessus

2. L'ajouter dans backend/db.py ou backend/core/database.py :

   ```python
   # Dans backend/db.py (ou backend/core/database.py)
   
   from sqlalchemy import text
   from sqlalchemy.exc import OperationalError
   import logging
   
   logger = logging.getLogger(__name__)
   
   # ... (autres imports et code existant)
   
   def check_connection(engine) -> bool:
       \"\"\"Vérifie la connexion à la base de données.\"\"\"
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
   ```

3. S'assurer que check_connection est exportée :

   ```python
   # En fin de fichier backend/db.py
   __all__ = [
       "Base",
       "engine", 
       "SessionLocal",
       "get_db",
       "check_connection",  # ← Ajouter ici
   ]
   ```

4. Relancer pytest
"""
