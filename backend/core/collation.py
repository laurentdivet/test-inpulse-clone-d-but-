from sqlalchemy import text
from backend.core.settings import settings

def mysql_collation() -> str | None:
    """
    Retourne la collation MySQL uniquement si on est sur MySQL.
    Sur SQLite → retourne None.
    """
    url = settings.DATABASE_URL.lower()

    if url.startswith("sqlite"):
        return None

    return "utf8mb4_unicode_ci"
