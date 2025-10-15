#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📊 Service : Dashboard Suppliers (Délice’Go v10.3 Stable ✅)
------------------------------------------------------------
Fournit l’accès aux vues SQL consolidées relatives aux fournisseurs :
 - Vue globale  → dashboard_suppliers_global
 - Top 5        → dashboard_suppliers_top5

Ces vues sont régénérées automatiquement par :
    backend/scripts/refresh_views.py

🔧 Utilisation CLI :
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
    Retourne les données agrégées de la vue `dashboard_suppliers_global`.

    Colonnes attendues :
        - supplier_name : nom du fournisseur
        - total_sales   : chiffre d’affaires total (ventes)
        - total_spent   : montant total dépensé (achats + commandes)
        - gross_margin  : marge brute totale (€)
        - gross_margin_rate : taux de marge brute (%)
    """
    query = text("SELECT * FROM dashboard_suppliers_global;")

    try:
        with SessionLocal() as session:
            rows = session.execute(query).mappings().all()
            if not rows:
                log.warning("⚠️ Aucun enregistrement trouvé dans `dashboard_suppliers_global`.")
                return []

            data = [dict(r) for r in rows]
            log.info(f"✅ {len(data)} lignes récupérées depuis dashboard_suppliers_global.")
            return data

    except OperationalError as e:
        log.error("❌ Erreur de connexion MySQL lors de la lecture de dashboard_suppliers_global.")
        log.debug(traceback.format_exc())
        return []

    except SQLAlchemyError as e:
        log.error("❌ Erreur SQL lors de la lecture de dashboard_suppliers_global.")
        log.debug(traceback.format_exc())
        return []

    except Exception as e:
        log.error(f"⚠️ Erreur inattendue dans get_suppliers_global() : {e}")
        log.debug(traceback.format_exc())
        return []

# ============================================================
# 🔹 Top 5 Fournisseurs
# ============================================================
def get_suppliers_top5() -> list[dict[str, Any]]:
    """
    Retourne les 5 meilleurs fournisseurs selon la vue `dashboard_suppliers_top5`.

    Colonnes attendues :
        - supplier_name : nom du fournisseur
        - total_spent   : montant total des achats
        - total_orders  : nombre total de commandes
        - avg_margin_rate : taux moyen de marge brute (%)
    """
    query = text("SELECT * FROM dashboard_suppliers_top5;")

    try:
        with SessionLocal() as session:
            rows = session.execute(query).mappings().all()
            if not rows:
                log.warning("⚠️ Aucun enregistrement trouvé dans `dashboard_suppliers_top5`.")
                return []

            data = [dict(r) for r in rows]
            log.info(f"✅ {len(data)} lignes récupérées depuis dashboard_suppliers_top5.")
            return data

    except OperationalError:
        log.error("❌ Erreur de connexion MySQL lors de la lecture de dashboard_suppliers_top5.")
        log.debug(traceback.format_exc())
        return []

    except SQLAlchemyError:
        log.error("❌ Erreur SQL lors de la lecture de dashboard_suppliers_top5.")
        log.debug(traceback.format_exc())
        return []

    except Exception as e:
        log.error(f"⚠️ Erreur inattendue dans get_suppliers_top5() : {e}")
        log.debug(traceback.format_exc())
        return []

# ============================================================
# 🔹 Fonction utilitaire commune (optionnelle)
# ============================================================
def get_dashboard_view(view_name: str) -> list[dict[str, Any]]:
    """
    🔧 Fonction générique pour lire une vue SQL de dashboard.
    Exemple : get_dashboard_view('dashboard_suppliers_top5')
    """
    query = text(f"SELECT * FROM {view_name};")

    try:
        with SessionLocal() as session:
            rows = session.execute(query).mappings().all()
            data = [dict(r) for r in rows]
            log.info(f"✅ {len(data)} lignes récupérées depuis {view_name}.")
            return data
    except Exception:
        log.error(f"❌ Erreur lors de la lecture de la vue {view_name}.")
        log.debug(traceback.format_exc())
        return []

# ============================================================
# 🔹 CLI Debug / Exécution directe
# ============================================================
if __name__ == "__main__":
    print("📊 [Dashboard Suppliers] Diagnostic complet Délice’Go v10.3\n")

    try:
        # --- Vue globale ---
        print("🧾 Vue globale fournisseurs :")
        global_data = get_suppliers_global()
        if global_data:
            for row in global_data:
                name = row.get("supplier_name", "Inconnu")
                margin = row.get("gross_margin_rate", "N/A")
                sales = row.get("total_sales", 0.0)
                print(f"  - {name:<30} → {margin:>6}% de marge | {sales:>12,.2f} € CA")
        else:
            print("🚫 Aucune donnée trouvée dans la vue globale.")

        # --- Top 5 Fournisseurs ---
        print("\n🏆 Top 5 Fournisseurs :")
        top5_data = get_suppliers_top5()
        if top5_data:
            for i, row in enumerate(top5_data, start=1):
                name = row.get("supplier_name", "Inconnu")
                spent = row.get("total_spent", 0.0)
                avg_margin = row.get("avg_margin_rate", "N/A")
                print(f"  {i}. {name:<30} → {spent:>12,.2f} € | {avg_margin}% marge moyenne")
        else:
            print("🚫 Aucune donnée trouvée dans le top 5.")

    except Exception:
        print("❌ Erreur pendant le diagnostic CLI :")
        traceback.print_exc()

    print("\n✅ Fin du diagnostic dashboard_suppliers.py")
