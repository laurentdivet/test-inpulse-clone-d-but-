#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🚀 Délice’Go – Main Application (v11.2 FULL STABLE ✅)
------------------------------------------------------------
Fusion FastAPI + Dash :
 • API REST (prévisions, pipeline, monitoring, espace client)
 • Dashboards Plotly Dash (sales, pipeline, monitoring, clients)
 • Séparation claire Internal / Public
 • Initialisation unique (évite effet stroboscopique)
 • Routeur d'auth intégré si disponible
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

dotenv_loaded_from: str | None = None
if os.path.exists(dotenv_backend):
    load_dotenv(dotenv_backend)
    dotenv_loaded_from = dotenv_backend
elif os.path.exists(dotenv_root):
    load_dotenv(dotenv_root)
    dotenv_loaded_from = dotenv_root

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
# 🚀 Initialisation FastAPI
# ============================================================
app = FastAPI(
    title="Délice’Go Backend",
    version="11.2.0-full-stable",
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

# Origins usuelles en dev
allow_origins_default = {
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:8000",
    "http://127.0.0.1:8000",
}
if allow_origins != ["*"]:
    allow_origins = list(set(allow_origins) | allow_origins_default)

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
    from backend.db import check_connection, init_db  # type: ignore

    check_connection()
    init_db()
    logger.info("✅ Connexion à la base réussie.")
except Exception as e:
    logger.exception("💥 Échec de connexion à la base : %s", e)

# ============================================================
# 🧩 Imports des routers API
# ============================================================
try:
    from backend.api.routers import (
        analytics,
        forecasts,
        forecasts_stats,
        dashboard,
        pipeline,
        pipeline_stats,
        monitoring,
        menu_items,
        mock_orders,
    )
    logger.info("✅ Routers publics importés.")
except Exception as e:
    logger.exception("💥 Échec import routers publics : %s", e)
    analytics = forecasts = forecasts_stats = dashboard = pipeline = pipeline_stats = monitoring = menu_items = mock_orders = None  # type: ignore

# 🔒 Router interne : Customer Orders
try:
    from backend.api.internal import customer_orders_routes as customer_orders_internal
    logger.info("✅ Router interne 'customer_orders_routes' importé.")
except Exception as e:
    logger.exception("💥 Échec import router interne customer_orders_routes : %s", e)
    customer_orders_internal = None  # type: ignore

# 🔒 Autres routers internes (inventory, stores, monitoring, purchases, notifications...)
try:
    from backend.api.internal.routers import (
        inventory_management,
        stores_dashboard,
        model_quality,
        purchases_workflow,
        notifications,
        suppliers_dashboard,
        reports,
        users_management,
    )
    logger.info("✅ Routers internes additionnels importés.")
except Exception as e:
    logger.exception("💥 Échec import routers internes additionnels : %s", e)
    inventory_management = stores_dashboard = model_quality = None  # type: ignore
    purchases_workflow = notifications = suppliers_dashboard = reports = users_management = None  # type: ignore

# 🔑 Auth router
try:
    from backend.routes import auth  # doit exposer `router`
    HAS_AUTH = True
    logger.info("✅ Routeur d’auth importé.")
except Exception:
    HAS_AUTH = False
    logger.info("ℹ️ Routeur d’auth non trouvé (backend.routes.auth).")

# ============================================================
# 🧩 Montage des routes REST
# ============================================================
if analytics:
    app.include_router(analytics.router, prefix="/api/analytics", tags=["analytics"])
if forecasts:
    app.include_router(forecasts.router, prefix="/api/forecasts", tags=["forecasts"])
if forecasts_stats:
    app.include_router(forecasts_stats.router, prefix="/api/forecasts/stats", tags=["forecast_stats"])
if dashboard:
    app.include_router(dashboard.router, prefix="/api/dashboard", tags=["dashboard"])
    app.include_router(dashboard.router, prefix="/api/internal/dashboard", tags=["dashboard_internal"])
if pipeline:
    app.include_router(pipeline.router, prefix="/api/pipeline", tags=["pipeline"])
if pipeline_stats:
    app.include_router(pipeline_stats.router, prefix="/api/pipeline/stats", tags=["pipeline_stats"])
if monitoring:
    app.include_router(monitoring.router, prefix="/api/monitoring", tags=["monitoring"])
if menu_items:
    app.include_router(menu_items.router)
if mock_orders:
    app.include_router(mock_orders.router)

# ✅ MONTAGE CORRIGÉ : routes internes Customer Orders (déjà préfixées dans le router)
if customer_orders_internal:
    app.include_router(
        customer_orders_internal.router,
        tags=["internal_customer_orders"],
    )
    logger.info("🔒 Router interne monté sur /api/internal/customer-orders")
else:
    logger.warning("⚠️ Aucun router interne 'customer_orders_routes' monté.")

# Monter les autres routers internes si présents (leurs modules définissent déjà le `prefix`)
for mod in (
    inventory_management,
    stores_dashboard,
    model_quality,
    purchases_workflow,
    notifications,
    suppliers_dashboard,
    reports,
    users_management,
):
    if mod:
        try:
            app.include_router(mod.router)
            logger.info("🔒 Router interne monté: %s", getattr(mod, "__name__", str(mod)))
        except Exception as e:
            logger.exception("⚠️ Échec montage router interne %s : %s", getattr(mod, "__name__", str(mod)), e)

if HAS_AUTH:
    app.include_router(auth.router)
    logger.info("🔑 Router d’auth monté.")

logger.info("✅ Tous les routeurs REST montés avec succès.")

# ============================================================
# 📊 Dashboards – Initialisation unique
# ============================================================
if not getattr(app.state, "dash_mounted", False):
    try:
        from dash import Dash

        def mount_dash(path: str, layout_register_callable):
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
        logger.info("✅ Dashboards montés avec succès." if mounted_any else "ℹ️ Aucun dashboard monté.")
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
    return {"status": "ok", "service": "Délice’Go API", "version": "11.2.0"}

@app.get("/")
def root():
    """Point d’entrée principal."""
    return {
        "status": "ok",
        "message": "Délice’Go backend running 🚀",
        "version": "11.2.0-full-stable",
        "routes": {
            "internal": "/api/internal/customer-orders/*",
            "public": "/api/*",
            "auth": "/auth/*" if HAS_AUTH else "non monté",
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
