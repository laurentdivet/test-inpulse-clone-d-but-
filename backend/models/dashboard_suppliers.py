#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
Service : Dashboard Suppliers
------------------------------------------------------------
Permet de récupérer les vues SQL consolidées liées aux fournisseurs :
- Vue globale (dashboard_suppliers_global)
- Top 5 fournisseurs (dashboard_suppliers_top5)

Ces vues sont générées automatiquement par :
    backend/scripts/refresh_views.py

Utilisation CLI :
    PYTHONPATH=. python3 backend/services/dashboard_suppliers.py
============================================================
"""

from __future__ import annotations
from typing import Any
import traceback
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError, OperationalError
from backend.db import SessionLocal
from backend.services.logging_config import get_logger

# ============================================================
# 🧩 Initialisation du logger
# ============================================================
log = get_logger("dashboard_suppliers")

# ============================================================
# 🔹 Vue globale fournisseurs
# ============================================================
def get_suppliers_global() -> list[dict[str, Any]]:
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
                log.warning("⚠️ Aucune donnée trouvée dans la vue `dashboard_suppliers_global`.")
                return []

            data = [dict(row) for row in rows]
            log.info(f"✅ {len(data)} lignes récupérées depuis dashboard_suppliers_global.")
            return data

    except OperationalError as e:
        log.error("❌ Erreur de connexion MySQL (dashboard_suppliers_global).")
        log.exception(e)
        return []

    except SQLAlchemyError as e:
        log.error("❌ Erreur SQL lors de la lecture de dashboard_suppliers_global.")
        log.exception(e)
        return []

    except Exception as e:
        log.error(f"⚠️ Erreur inattendue dans get_suppliers_global() : {e}")
        log.exception(e)
        return []


# ============================================================
# 🔹 Top 5 Fournisseurs
# ============================================================
def get_suppliers_top5() -> list[dict[str, Any]]:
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
                log.warning("⚠️ Aucune donnée trouvée dans la vue `dashboard_suppliers_top5`.")
                return []

            data = [dict(row) for row in rows]
            log.info(f"✅ {len(data)} lignes récupérées depuis dashboard_suppliers_top5.")
            return data

    except OperationalError as e:
        log.error("❌ Erreur de connexion MySQL (dashboard_suppliers_top5).")
        log.exception(e)
        return []

    except SQLAlchemyError as e:
        log.error("❌ Erreur SQL lors de la lecture de dashboard_suppliers_top5.")
        log.exception(e)
        return []

    except Exception as e:
        log.error(f"⚠️ Erreur inattendue dans get_suppliers_top5() : {e}")
        log.exception(e)
        return []


# ============================================================
# 🔹 CLI Debug (exécution directe)
# ============================================================
if __name__ == "__main__":
    print("📊 [Dashboard Suppliers] Diagnostic en cours...\n")

    try:
        # --- Vue globale ---
        print("🧾 Vue globale fournisseurs :")
        global_data = get_suppliers_global()
        if global_data:
            for row in global_data:
                name = row.get("supplier_name", "Inconnu")
                margin = row.get("gross_margin_rate", "N/A")
                print(f"  - {name:<30} → Marge : {margin}%")
        else:
            print("🚫 Aucune donnée trouvée dans la vue globale.")

        # --- Top 5 Fournisseurs ---
        print("\n🏆 Top 5 Fournisseurs :")
        top5_data = get_suppliers_top5()
        if top5_data:
            for i, row in enumerate(top5_data, start=1):
                name = row.get("supplier_name", "Inconnu")
                spent = row.get("total_spent", 0.0)
                print(f"  {i}. {name:<30} → {spent:,.2f} € dépensés")
        else:
            print("🚫 Aucune donnée trouvée dans le top 5.")

    except Exception as e:
        print("❌ Erreur pendant le diagnostic CLI :")
        traceback.print_exc()

    print("\n✅ Fin du diagnostic dashboard_suppliers.py")
