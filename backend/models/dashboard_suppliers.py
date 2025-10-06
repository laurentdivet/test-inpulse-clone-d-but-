#!/usr/bin/env python3
"""
Service : Dashboard Suppliers
----------------------------------------
Permet de récupérer les vues SQL consolidées liées aux fournisseurs :
- Vue globale (dashboard_suppliers_global)
- Top 5 fournisseurs (dashboard_suppliers_top5)

Ces vues sont générées par le script : scripts/refresh_views.py
"""

import traceback
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError, OperationalError
from db import SessionLocal


# ======================================================
# 🔹 Vue globale fournisseurs
# ======================================================
def get_suppliers_global() -> list[dict]:
    """
    Retourne la vue consolidée `dashboard_suppliers_global`.

    Champs attendus :
    - supplier_name
    - total_sales : chiffre d’affaires total
    - total_spent : dépenses totales (achats + commandes)
    - gross_margin : marge brute totale
    - gross_margin_rate : taux de marge (%)
    """
    query = text("SELECT * FROM dashboard_suppliers_global;")

    try:
        with SessionLocal() as session:
            rows = session.execute(query).mappings().all()

            if not rows:
                print("ℹ️ Aucune donnée trouvée dans la vue `dashboard_suppliers_global`.")
                return []

            data = [dict(row) for row in rows]
            print(f"✅ {len(data)} lignes récupérées depuis dashboard_suppliers_global.")
            return data

    except OperationalError as e:
        print("❌ Erreur de connexion MySQL : vérifie la base ou les vues SQL.")
        print(f"Détail : {e}")
        return []

    except SQLAlchemyError as e:
        print(f"❌ Erreur SQL lors de la lecture de dashboard_suppliers_global : {e}")
        traceback.print_exc()
        return []

    except Exception as e:
        print(f"⚠️ Erreur inattendue dans get_suppliers_global() : {e}")
        traceback.print_exc()
        return []


# ======================================================
# 🔹 Top 5 Fournisseurs
# ======================================================
def get_suppliers_top5() -> list[dict]:
    """
    Retourne les 5 meilleurs fournisseurs selon la vue `dashboard_suppliers_top5`.

    Champs attendus :
    - supplier_name
    - total_spent : montant total des achats
    - total_orders : nombre de commandes
    - avg_margin_rate : marge moyenne (%)
    """
    query = text("SELECT * FROM dashboard_suppliers_top5;")

    try:
        with SessionLocal() as session:
            rows = session.execute(query).mappings().all()

            if not rows:
                print("ℹ️ Aucune donnée trouvée dans la vue `dashboard_suppliers_top5`.")
                return []

            data = [dict(row) for row in rows]
            print(f"✅ {len(data)} lignes récupérées depuis dashboard_suppliers_top5.")
            return data

    except OperationalError as e:
        print("❌ Erreur de connexion MySQL : vérifie la base ou les vues SQL.")
        print(f"Détail : {e}")
        return []

    except SQLAlchemyError as e:
        print(f"❌ Erreur SQL lors de la lecture de dashboard_suppliers_top5 : {e}")
        traceback.print_exc()
        return []

    except Exception as e:
        print(f"⚠️ Erreur inattendue dans get_suppliers_top5() : {e}")
        traceback.print_exc()
        return []


# ======================================================
# 🔹 CLI Debug (test manuel)
# ======================================================
if __name__ == "__main__":
    print("📊 [Dashboard Suppliers] Diagnostic en cours...\n")

    print("🧾 Vue globale fournisseurs :")
    global_data = get_suppliers_global()
    if global_data:
        for row in global_data:
            print(f"  - {row['supplier_name']}: {row.get('gross_margin_rate', 'N/A')}% marge")
    else:
        print("🚫 Aucune donnée dans la vue globale.")

    print("\n🏆 Top 5 Fournisseurs :")
    top5_data = get_suppliers_top5()
    if top5_data:
        for row in top5_data:
            print(f"  - {row['supplier_name']}: {row.get('total_spent', 0):,.2f} € dépensés")
    else:
        print("🚫 Aucune donnée dans le top 5.")

    print("\n✅ Fin du diagnostic dashboard_suppliers.py")
