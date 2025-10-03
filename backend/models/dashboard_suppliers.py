from sqlalchemy import text
from db import SessionLocal

# === Session ===
session = SessionLocal()

def get_suppliers_global():
    """
    Retourne la vue consolidée : CA, dépenses, marge brute et taux de marge par fournisseur.
    """
    query = text("SELECT * FROM dashboard_suppliers_global;")
    rows = session.execute(query).mappings().all()
    return [dict(row) for row in rows]


def get_suppliers_top5():
    """
    Retourne les Top 5 fournisseurs par CA et par Marge brute.
    """
    query = text("SELECT * FROM dashboard_suppliers_top5;")
    rows = session.execute(query).mappings().all()
    return [dict(row) for row in rows]


if __name__ == "__main__":
    print("📊 Vue globale fournisseurs")
    for row in get_suppliers_global():
        print(row)

    print("\n🏆 Top 5 Fournisseurs")
    for row in get_suppliers_top5():
        print(row)
