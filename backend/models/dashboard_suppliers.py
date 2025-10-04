"""
Service Dashboard Suppliers
Permet de récupérer les vues SQL consolidées liées aux fournisseurs :
- Vue globale : CA, dépenses, marges
- Top 5 : par CA, achats et commandes

Ces vues sont créées via `scripts/refresh_views.py`.
"""

from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from db import SessionLocal


# ======================================================
# 🔹 Vue globale fournisseurs
# ======================================================
def get_suppliers_global() -> list[dict]:
    """
    Retourne la vue consolidée :
    - total_sales : chiffre d'affaires réel
    - total_spent : dépenses totales (achats + commandes)
    - gross_margin : marge brute totale
    - gross_margin_rate : taux de marge (%)
    """
    try:
        with SessionLocal() as session:
            query = text("SELECT * FROM dashboard_suppliers_global;")
            rows = session.execute(query).mappings().all()

            if not rows:
                print("ℹ️ Aucune donnée trouvée dans dashboard_suppliers_global")

            return [dict(row) for row in rows]

    except SQLAlchemyError as e:
        print(f"❌ Erreur SQL lors du chargement de dashboard_suppliers_global : {e}")
        return []
    except Exception as e:
        print(f"⚠️ Erreur inattendue : {e}")
        return []


# ======================================================
# 🔹 Top 5 Fournisseurs
# ======================================================
def get_suppliers_top5() -> list[dict]:
    """
    Retourne les Top 5 fournisseurs par :
    - dépenses (total_spent)
    - achats (total_purchases)
    - commandes (total_orders)
    """
    try:
        with SessionLocal() as session:
            query = text("SELECT * FROM dashboard_suppliers_top5;")
            rows = session.execute(query).mappings().all()

            if not rows:
                print("ℹ️ Aucune donnée trouvée dans dashboard_suppliers_top5")

            return [dict(row) for row in rows]

    except SQLAlchemyError as e:
        print(f"❌ Erreur SQL lors du chargement de dashboard_suppliers_top5 : {e}")
        return []
    except Exception as e:
        print(f"⚠️ Erreur inattendue : {e}")
        return []


# ======================================================
# 🔹 Mode CLI direct (debug)
# ======================================================
if __name__ == "__main__":
    print("📊 Vue globale fournisseurs :")
    global_data = get_suppliers_global()
    if global_data:
        for row in global_data:
            print(row)
    else:
        print("🚫 Aucune donnée dans la vue globale.")

    print("\n🏆 Top 5 Fournisseurs :")
    top5_data = get_suppliers_top5()
    if top5_data:
        for row in top5_data:
            print(row)
    else:
        print("🚫 Aucune donnée dans le top 5.")
