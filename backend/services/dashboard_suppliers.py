#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📊 Service : Dashboard Suppliers (Délice’Go v14.x FULL STABLE)
------------------------------------------------------------
Lecture des vues SQL consolidées liées aux fournisseurs :
 - dashboard_suppliers_global
 - dashboard_suppliers_top5
============================================================
"""

from __future__ import annotations

from typing import Any
import traceback

from sqlalchemy import text
from sqlalchemy.exc import OperationalError, ProgrammingError, SQLAlchemyError

from backend.db import SessionLocal
from backend.services.logging_config import get_logger

# ============================================================
# Logger
# ============================================================
log = get_logger("dashboard_suppliers")


# ============================================================
# Vue : Suppliers GLOBAL
# ============================================================
def get_suppliers_global() -> list[dict[str, Any]]:
    """Lecture de la vue `dashboard_suppliers_global`."""
    query = text("SELECT * FROM dashboard_suppliers_global;")

    try:
        with SessionLocal() as session:
            rows = session.execute(query).mappings().all()
            if not rows:
                log.warning("⚠️ Vue vide : dashboard_suppliers_global.")
                return []

            data = [dict(r) for r in rows]
            log.info(f"✅ {len(data)} lignes chargées (dashboard_suppliers_global).")
            return data

    except OperationalError:
        log.error("❌ MySQL inaccessible pour 'dashboard_suppliers_global'.")
    except ProgrammingError:
        log.error("❌ Vue 'dashboard_suppliers_global' introuvable.")
    except SQLAlchemyError:
        log.error("❌ Erreur SQL dans get_suppliers_global().")
        log.debug(traceback.format_exc())
    except Exception:
        log.error("⚠️ Erreur inattendue dans get_suppliers_global().")
        log.debug(traceback.format_exc())

    return []


# ============================================================
# Vue : Suppliers TOP 5
# ============================================================
def get_suppliers_top5() -> list[dict[str, Any]]:
    """Lecture de la vue `dashboard_suppliers_top5`."""
    query = text("SELECT * FROM dashboard_suppliers_top5;")

    try:
        with SessionLocal() as session:
            rows = session.execute(query).mappings().all()
            if not rows:
                log.warning("⚠️ Vue vide : dashboard_suppliers_top5.")
                return []

            data = [dict(r) for r in rows]
            log.info(f"🏆 {len(data)} lignes chargées (Top 5 fournisseurs).")
            return data

    except OperationalError:
        log.error("❌ MySQL inaccessible pour 'dashboard_suppliers_top5'.")
    except ProgrammingError:
        log.error("❌ Vue 'dashboard_suppliers_top5' introuvable.")
    except SQLAlchemyError:
        log.error("❌ Erreur SQL dans get_suppliers_top5().")
        log.debug(traceback.format_exc())
    except Exception:
        log.error("⚠️ Erreur inattendue dans get_suppliers_top5().")
        log.debug(traceback.format_exc())

    return []


# ============================================================
# Vue générique sécurisée
# ============================================================
def get_dashboard_view(view_name: str) -> list[dict[str, Any]]:
    """
    Lecture générique d'une vue du dashboard.
    Protection anti-injection : lettres / chiffres / underscores uniquement.
    """
    if not view_name.replace("_", "").isalnum():
        log.error(f"⛔ Nom de vue invalide : '{view_name}'")
        return []

    query = text(f"SELECT * FROM `{view_name}`;")

    try:
        with SessionLocal() as session:
            rows = session.execute(query).mappings().all()
            data = [dict(r) for r in rows]
            log.info(f"📥 {len(data)} lignes chargées depuis `{view_name}`.")
            return data

    except ProgrammingError:
        log.error(f"❌ Vue '{view_name}' inexistante.")
        log.debug(traceback.format_exc())
    except SQLAlchemyError:
        log.error(f"❌ Erreur SQL lors de la lecture de `{view_name}`.")
        log.debug(traceback.format_exc())
    except Exception:
        log.error(f"⚠️ Erreur inattendue dans get_dashboard_view('{view_name}')")
        log.debug(traceback.format_exc())

    return []
