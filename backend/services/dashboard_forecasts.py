#!/usr/bin/env python3
"""
============================================================
Service : Dashboard Forecasts
------------------------------------------------------------
Expose des fonctions de lecture pour les vues / tables liées
aux prévisions de ventes :
 - Vue globale agrégée : dashboard_forecasts_overview
 - Vue détaillée par produit / jour : dashboard_forecasts_by_item
 - Table brute : forecast_details (fallback si les vues n’existent pas)

Ces vues sont régénérées par :
    backend/scripts/refresh_views.py
============================================================
"""

import traceback
from typing import List, Dict, Any

from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError, OperationalError, ProgrammingError
from backend.db import SessionLocal


# ======================================================
# 🔹 Vue globale des prévisions
# ======================================================
def get_forecasts_overview() -> List[Dict[str, Any]]:
    """
    Retourne les agrégats de prévision (vue : dashboard_forecasts_overview).
    Champs attendus :
        - forecast_date
        - total_predicted_sales, total_actual_sales
        - avg_mape, avg_rmse, avg_mae
        - nb_items, nb_stores, accuracy_rate, model_version
    """
    query = text("SELECT * FROM dashboard_forecasts_overview;")

    try:
        with SessionLocal() as session:
            rows = session.execute(query).mappings().all()
            data = [dict(r) for r in rows]

            if not data:
                print("ℹ️ Aucune donnée trouvée dans `dashboard_forecasts_overview`.")
            else:
                print(f"✅ {len(data)} lignes chargées depuis dashboard_forecasts_overview.")

            return data

    except (OperationalError, ProgrammingError) as e:
        print("❌ Vue `dashboard_forecasts_overview` indisponible (vérifie `refresh_views.py`).")
        print(f"Détail : {e}")
        return []
    except SQLAlchemyError as e:
        print(f"❌ Erreur SQL sur `dashboard_forecasts_overview` : {e}")
        traceback.print_exc()
        return []
    except Exception as e:
        print(f"⚠️ Erreur inattendue dans get_forecasts_overview() : {e}")
        traceback.print_exc()
        return []


# ======================================================
# 🔹 Vue détaillée (produit / point de vente / jour)
# ======================================================
def get_forecasts_by_item(limit: int = 200) -> List[Dict[str, Any]]:
    """
    Retourne les détails de prévisions (vue : dashboard_forecasts_by_item).
    Champs :
        - date, menu_item_id, menu_item_name
        - store_id, store_name
        - predicted_sales, actual_sales, mape, rmse, mae
        - forecast_horizon, model_version
    """
    query = text("""
        SELECT *
        FROM dashboard_forecasts_by_item
        ORDER BY forecast_date DESC, menu_item_name ASC
        LIMIT :lim;
    """)

    try:
        with SessionLocal() as session:
            rows = session.execute(query, {"lim": int(limit)}).mappings().all()
            data = [dict(r) for r in rows]

            if not data:
                print("ℹ️ Aucune donnée trouvée dans `dashboard_forecasts_by_item`.")
            else:
                print(f"✅ {len(data)} lignes chargées depuis dashboard_forecasts_by_item.")

            return data

    # --- Fallback si la vue n’existe pas encore ---
    except (OperationalError, ProgrammingError) as e:
        print("⚠️ Vue `dashboard_forecasts_by_item` indisponible. Fallback sur `forecast_details`.")
        print(f"Détail : {e}")

        try:
            with SessionLocal() as session:
                fallback_query = text("""
                    SELECT
                        date,
                        menu_item_id,
                        store_id,
                        predicted_sales,
                        actual_sales,
                        forecast_horizon,
                        model_version,
                        mae, rmse, mape
                    FROM forecast_details
                    ORDER BY date DESC
                    LIMIT :lim;
                """)
                fb = session.execute(fallback_query, {"lim": int(limit)}).mappings().all()
                data = [dict(r) for r in fb]
                print(f"✅ Fallback `forecast_details` : {len(data)} lignes récupérées.")
                return data

        except Exception as e2:
            print(f"❌ Fallback échoué : {e2}")
            traceback.print_exc()
            return []

    except SQLAlchemyError as e:
        print(f"❌ Erreur SQL sur `dashboard_forecasts_by_item` : {e}")
        traceback.print_exc()
        return []
    except Exception as e:
        print(f"⚠️ Erreur inattendue dans get_forecasts_by_item() : {e}")
        traceback.print_exc()
        return []


# ======================================================
# 🔹 Table brute forecast_details (debug / fallback)
# ======================================================
def get_forecast_details_latest(limit: int = 500) -> List[Dict[str, Any]]:
    """
    Lit directement la table `forecast_details`.
    Utile pour le debug ou les cas où les vues SQL ne sont pas encore créées.
    """
    query = text("""
        SELECT
            id, date, sales_forecast_id, menu_item_id, store_id,
            predicted_sales, actual_sales, forecast_horizon, model_version,
            mae, rmse, mape, created_at, updated_at
        FROM forecast_details
        ORDER BY date DESC, id DESC
        LIMIT :lim;
    """)

    try:
        with SessionLocal() as session:
            rows = session.execute(query, {"lim": int(limit)}).mappings().all()
            data = [dict(r) for r in rows]

            print(f"✅ {len(data)} lignes récupérées depuis forecast_details.")
            return data

    except SQLAlchemyError as e:
        print(f"❌ Erreur SQL sur `forecast_details` : {e}")
        traceback.print_exc()
        return []
    except Exception as e:
        print(f"⚠️ Erreur inattendue dans get_forecast_details_latest() : {e}")
        traceback.print_exc()
        return []


# ======================================================
# 🔹 CLI Debug
# ======================================================
if __name__ == "__main__":
    print("📊 [Dashboard Forecasts] Diagnostic en cours...\n")

    print("🔸 Vue globale :")
    overview = get_forecasts_overview()
    print(f"   → {len(overview)} ligne(s)\n")

    print("🔸 Vue par produit :")
    by_item = get_forecasts_by_item(limit=10)
    print(f"   → {len(by_item)} ligne(s)\n")

    print("🔸 Détails bruts :")
    details = get_forecast_details_latest(limit=10)
    print(f"   → {len(details)} ligne(s)\n")

    print("✅ Fin du diagnostic dashboard_forecasts.py")
