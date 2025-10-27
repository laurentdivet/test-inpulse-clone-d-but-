#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🚀 Délice’Go – Main Application (v11.0 FULL STABLE ✅)
------------------------------------------------------------
Fusion FastAPI + Dash :
 • API REST (prévisions, pipeline, monitoring, espace client)
 • Dashboards Plotly Dash (sales, pipeline, monitoring, clients)
 • Séparation claire Internal / Public
 • Initialisation unique (évite effet stroboscopique)
============================================================
"""

from __future__ import annotations
import os
import sys
import logging
from typing import Iterable
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.wsgi import WSGIMiddleware
from dotenv import load_dotenv

# ============================================================
# 📁 Contexte projet & environnement
# ============================================================
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))  # backend/
PROJECT_ROOT = os.path.abspath(os.path.join(CURRENT_DIR, ".."))  # racine du projet

if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

dotenv_backend = os.path.join(CURRENT_DIR, ".env")
dotenv_root = os.path.join(PROJECT_ROOT, ".env")

if os.path.exists(dotenv_backend):
    load_dotenv(dotenv_backend)
    dotenv_loaded_from = dotenv_backend
elif os.path.exists(dotenv_root):
    load_dotenv(dotenv_root)
    dotenv_loaded_from = dotenv_root
else:
    dotenv_loaded_from = None

# ============================================================
# 🧾 Logging global
# ============================================================
logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("backend.main")
logger.info(
    "🔎 Variables d’environnement %s",
    f"chargées depuis : {dotenv_loaded_from}" if dotenv_loaded_from else "aucun .env trouvé",
)

# ============================================================
# 🚀 Initialisation de FastAPI
# ============================================================
app = FastAPI(
    title="Délice’Go Backend",
    version="11.0.0-full-stable",
    description="Backend unifié (Internal + Public + Dashboards intégrés)",
)

# ============================================================
# 🌍 Configuration CORS
# ============================================================
allow_origins_env = os.getenv("CORS_ALLOW_ORIGINS", "*")
allow_origins = (
    ["*"]
    if allow_origins_env.strip() == "*"
    else [o.strip() for o in allow_origins_env.split(",") if o.strip()]
)
if not allow_origins:
    allow_origins = ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allow_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================================
# 🗄️ Base de données
# ============================================================
try:
    from backend.db import check_connection, init_db

    check_connection()
    init_db()
    logger.info("✅ Connexion à la base réussie.")
except Exception as e:
    logger.exception("💥 Échec de connexion à la base : %s", e)

# ============================================================
# 🧩 Imports des routers API (ordre logique)
# ============================================================
from backend.api.routers import (
    analytics,         # ✅ vues forecast_vs_actual
    forecasts,
    forecasts_stats,
    dashboard,
    pipeline,
    pipeline_stats,
    monitoring,
    menu_items,        # ✅ API frontend Menu
    mock_orders,       # ✅ commandes clients factices
)

# 🔸 ROUTEURS INTERNES (namespace /api/internal/…)
#     -> ajoute le routeur Customer Orders Dashboard
from backend.api.internal.routers import (
    customer_orders_dashboard,   # → /api/internal/customer-orders/*
)

# ============================================================
# 🧩 Montage des routes REST
# ============================================================
app.include_router(analytics.router, prefix="/api/analytics", tags=["analytics"])
app.include_router(forecasts.router, prefix="/api/forecasts", tags=["forecasts"])
app.include_router(forecasts_stats.router, prefix="/api/forecasts/stats", tags=["forecast_stats"])

# Dashboard (double montage : public + internal pour compat tests)
app.include_router(dashboard.router, prefix="/api/dashboard", tags=["dashboard"])
app.include_router(dashboard.router, prefix="/api/internal/dashboard", tags=["dashboard_internal"])

app.include_router(pipeline.router, prefix="/api/pipeline", tags=["pipeline"])
app.include_router(pipeline_stats.router, prefix="/api/pipeline/stats", tags=["pipeline_stats"])
app.include_router(monitoring.router, prefix="/api/monitoring", tags=["monitoring"])
app.include_router(menu_items.router)   # → /api/menu-items
app.include_router(mock_orders.router)  # → /api/customers/{id}/orders (mock)

# 🔹 Montage du routeur interne Customer Orders (corrige les 404)
#     Le préfixe est déjà défini dans le routeur : /api/internal/customer-orders
app.include_router(customer_orders_dashboard.router)

logger.info("✅ Tous les routeurs REST montés avec succès.")

# ============================================================
# 📊 Dashboards – Initialisation unique
# ============================================================
if not getattr(app.state, "dash_mounted", False):
    try:
        from dash import Dash

        def mount_dash(path: str, layout_register_callable) -> None:
            """Monte une app Dash à un chemin spécifique."""
            dash_app = Dash(
                __name__,
                requests_pathname_prefix=f"{path}/",
                suppress_callback_exceptions=True,
            )
            layout_register_callable(dash_app)
            app.mount(path, WSGIMiddleware(dash_app.server))
            logger.info("📈 Dashboard monté sur %s", path)

        def _try_import_layout(candidates: Iterable[str]):
            """Cherche une fonction `register_layout` dans plusieurs modules possibles."""
            for mod_path in candidates:
                try:
                    mod = __import__(mod_path, fromlist=["register_layout"])
                    return getattr(mod, "register_layout")
                except Exception:
                    continue
            return None

        dashboards_specs = {
            "/dashboard/overview": ["backend.dashboards.dashboard_overview"],
            "/dashboard/sales": ["backend.dashboards.sales_dashboard"],
            "/dashboard/pipeline": ["backend.dashboards.pipeline_dashboard"],
            "/dashboard/monitoring": ["backend.dashboards.monitoring_dashboard"],
            "/dashboard/customer-orders": ["backend.dashboards.customer_orders_dashboard"],
            "/dashboard/mock-orders": ["backend.dashboards.mock_orders_dashboard"],
            "/dashboard/forecast-vs-actual": ["backend.dashboards.dashboard_forecast_vs_actual"],
        }

        mounted_any = False
        for path, candidates in dashboards_specs.items():
            register_layout = _try_import_layout(candidates)
            if register_layout:
                try:
                    mount_dash(path, register_layout)
                    mounted_any = True
                except Exception as e:
                    logger.warning("⚠️ Échec montage dashboard %s : %s", path, e)
            else:
                logger.info("ℹ️ Dashboard %s non disponible.", path)

        app.state.dash_mounted = True
        if mounted_any:
            logger.info("✅ Dashboards montés avec succès.")
        else:
            logger.info("ℹ️ Aucun dashboard monté (modules absents).")

    except Exception as e:
        logger.warning("⚠️ Dashboards non montés : %s", e)

# ============================================================
# 🧠 Import global des modèles ORM
# ============================================================
try:
    from backend.models import *  # noqa: F401,F403
    logger.info("🧠 Modèles ORM importés avec succès.")
except Exception as e:
    logger.warning("⚠️ Impossible de charger les modèles ORM : %s", e)

# ============================================================
# 🏁 Endpoints utilitaires
# ============================================================
@app.get("/health")
def health():
    """Vérifie la disponibilité du backend."""
    return {"status": "ok", "service": "Délice’Go API", "version": "11.0.0"}


@app.get("/")
def root():
    """Point d’entrée principal."""
    return {
        "status": "ok",
        "message": "Délice’Go backend running 🚀",
        "version": "11.0.0-full-stable",
        "routes": {
            "internal": "/api/*",
            "frontend": "/api/menu-items",
            "customers": "/api/customers/{id}/orders (mock)",
            "dashboards": "/dashboard/*",
        },
    }

# ============================================================
# 🔥 Mode exécution directe
# ============================================================
if __name__ == "__main__":
    import uvicorn
    logger.info("🚀 Lancement serveur FastAPI (localhost:8000)")
    uvicorn.run("backend.main:app", host="127.0.0.1", port=8000, reload=True)
