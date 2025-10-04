# backend/services/suppliers_service.py
from backend.db import SessionLocal
from sqlalchemy import text
from sqlalchemy.orm import Session


# ===========================
# Fonctions de récupération
# ===========================
def get_suppliers_global(db: Session):
    """
    Retourne la vue consolidée : CA, dépenses, marge brute et taux de marge par fournisseur.
    """
    query = text("SELECT * FROM dashboard_suppliers_global;")
    rows = db.execute(query).mappings().all()
    return [dict(row) for row in rows]


def get_suppliers_top5(db: Session):
    """
    Retourne les Top 5 fournisseurs par CA et par Marge brute.
    """
    query = text("SELECT * FROM dashboard_suppliers_top5;")
    rows = db.execute(query).mappings().all()
    return [dict(row) for row in rows]


# ===========================
# Exécution directe (CLI)
# ===========================
if __name__ == "__main__":
    print("📊 Vue globale fournisseurs :")
    with SessionLocal() as session:
        suppliers = get_suppliers_global(session)
        for row in suppliers:
            print(row)

        print("\n🏆 Top 5 Fournisseurs :")
        top5 = get_suppliers_top5(session)
        for row in top5:
            print(row)
