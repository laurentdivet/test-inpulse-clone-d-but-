# backend.db.py

"""Compatibilité légère : exporter engine/SessionLocal/Base depuis `backend.db`.

Historiquement le projet avait deux points d'entrée (backend.db et
backend.db) définissant chacun un `declarative_base()` distinct,
ce qui provoquait des problèmes de mappers non partagés. Pour stabiliser, on
réutilise l'engine/Base/SessionLocal uniques définis dans `backend.db`.
"""

from backend.db import engine, SessionLocal, Base


def get_db():
    """
    Dépendance FastAPI typique :
    from backend.db import get_db
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Important: importer les modèles ici assure que tous les modèles
# sont enregistrés dans Base.metadata lorsque le module database
# est importé (utile pour les tests et Alembic).
try:
    # Importer le package models pour enregistrer les mappings
    import backend.models  # noqa: F401
except Exception:
    # Ne pas échouer lors d'un import en environnement limité
    pass


def check_connection(timeout: int = 5) -> bool:
    """
    Vérifie que la base de données est joignable.

    Utilisé par les tests et scripts d'initialisation. Retourne True si
    la connexion fonctionne, sinon lève l'exception sous-jacente.
    """
    try:
        # use a short-lived connection and simple lightweight query
        with engine.connect() as conn:
            # some DBAPI/engines support execution_options timeout, ignore if not
            try:
                conn = conn.execution_options(timeout=timeout)
            except Exception:
                pass
            conn.execute("SELECT 1")
        return True
    except Exception:
        # remonter l'exception pour que l'appelant puisse logguer/faire fallback
        raise
