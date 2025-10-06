"""
✅ Test minimal de connexion à la base de données.
Permet de vérifier que SQLAlchemy, la configuration .env et les fixtures pytest fonctionnent.
"""

from sqlalchemy import text


def test_database_connection(db):
    """Teste si la connexion DB est fonctionnelle."""
    result = db.execute(text("SELECT 1"))
    value = result.scalar()
    assert value == 1, "❌ Échec de la connexion à la base de données"
