#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📊 Package Dashboards – Inpulse-AI Clone (Phase 9.15 stable)
------------------------------------------------------------
Contient tous les dashboards Plotly Dash intégrés à FastAPI :
 - overview_dashboard     → Vue globale
 - sales_dashboard        → Ventes & prévisions
 - pipeline_dashboard     → Exécutions du pipeline
 - monitoring_dashboard   → Supervision & alertes

Chaque module expose :
 - register_layout(app)   → Configure layout + callbacks (idempotent)
 - layout_content()       → (optionnel) contenu du dashboard
============================================================
"""

from __future__ import annotations

# ============================================================
# 🧩 Import explicite des modules dashboards
# ============================================================
from . import dashboard_overview
from . import sales_dashboard
from . import pipeline_dashboard
from . import monitoring_dashboard

# ============================================================
# 🧭 Métadonnées
# ============================================================
__version__ = "9.15.0"

__all__ = [
    "dashboard_overview",
    "sales_dashboard",
    "pipeline_dashboard",
    "monitoring_dashboard",
    "DASHBOARD_MODULES",
    "get_available_dashboards",
    "__version__",
]

# ============================================================
# 🔗 Registre des dashboards disponibles
# ============================================================
DASHBOARD_MODULES: dict[str, object] = {
    "overview": dashboard_overview,
    "sales": sales_dashboard,
    "pipeline": pipeline_dashboard,
    "monitoring": monitoring_dashboard,
}


# ============================================================
# ⚙️ Fonctions utilitaires
# ============================================================
def get_available_dashboards() -> list[str]:
    """
    Retourne la liste des dashboards disponibles.
    Utile pour du logging, du diagnostic ou de l’autodiscovery dynamique.
    """
    return list(DASHBOARD_MODULES.keys())


def register_all_dashboards(app) -> None:
    """
    Enregistre tous les dashboards dans une seule passe.
    Appelée depuis main.py pour initialiser les layouts Dash
    sans duplication (idempotent).
    """
    for name, module in DASHBOARD_MODULES.items():
        if hasattr(module, "register_layout"):
            try:
                module.register_layout(app)
                print(f"✅ Dashboard '{name}' initialisé avec succès.")
            except Exception as e:
                print(f"⚠️ Erreur lors de l’initialisation du dashboard '{name}': {e}")
        else:
            print(f"ℹ️ Dashboard '{name}' ne définit pas register_layout(app).")
