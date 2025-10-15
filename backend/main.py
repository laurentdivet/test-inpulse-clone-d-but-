#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🚀 Délice’Go – Main Application (v10.1 Stable)
------------------------------------------------------------
Fusion FastAPI + Dash :
 • API REST (prévisions, pipeline, monitoring, espace client)
 • Dashboards Plotly Dash
 • Séparation claire Internal / Public
 • Initialisation unique (évite effet stroboscopique)
============================================================
"""

import os
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.wsgi import WSGIMiddleware
from dotenv import load_dotenv
from dash import Dash

# ============================================================
# ⚙️ Environnement & Logging
# ============================================================
dotenv_path = os.path.join(os.getcwd(), ".env")
if os.path.exists(dotenv_path):
    load_dotenv(dotenv_path)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("backend.main")
logger.info(
    f"🔎 Variables d’environnement chargées depuis : "
    f"{dotenv_path if os.path.exists(dotenv_path) else '(aucun .env trouvé)'}"
)

# ============================================================
# 🗄️ Connexion Base de Données
# ============================================================
from backend.db import init_db

try:
    init_db()
    logger.info("✅ Connexion à la base réussie.")
except Exception as e:
    logger.exception(f"💥 Échec de connexion à la base : {e}")

# ============================================================
# 🚀 Application FastAPI
# ============================================================
app = FastAPI(
    title="Délice’Go Backend",
    version="10.1-delicego-stable",
    description="Backend unifié (Internal + Public + Dashboards intégrés)",
)

# --- CORS ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================================
# 🧩 ROUTES API
# ============================================================
# Chaque routeur gère déjà son propre prefix :
#   - Internal :  /api/internal/xxx
#   - Public   :  /api/public/xxx
# ============================================================

# --- Internal Routers (back-office / pipeline / monitoring) ---
INTERNAL_ROUTERS = [
    "dashboard",
    "forecasts",
    "forecasts_stats",
    "pipeline",
    "pipeline_stats",
    "monitoring",
    "inventory",
    "production",
]

for module_name in INTERNAL_ROUTERS:
    try:
        mod = __import__(f"backend.api.internal.routers.{module_name}", fromlist=["router"])
        app.include_router(mod.router)
        logger.info(f"✅ Module INTERNAL '{module_name}' monté avec succès.")
    except Exception as e:
        logger.info(f"ℹ️ Module INTERNAL '{module_name}' absent ou ignoré : {e}")

# --- Public Routers (Espace client / commandes en ligne) ---
PUBLIC_ROUTERS = [
    "menu",
    "customers",
    "delivery_slots",
    "orders_client",
]

for module_name in PUBLIC_ROUTERS:
    try:
        mod = __import__(f"backend.api.public.{module_name}", fromlist=["router"])
        app.include_router(mod.router)
        logger.info(f"✅ Module PUBLIC '{module_name}' chargé avec succès.")
    except Exception as e:
        logger.info(f"ℹ️ Module PUBLIC '{module_name}' absent ou ignoré : {e}")

# ============================================================
# 📊 Dashboards – Initialisation unique
# ============================================================
if not getattr(app.state, "dash_mounted", False):
    try:
        from backend.dashboards import (
            dashboard_overview,
            sales_dashboard,
            pipeline_dashboard,
            monitoring_dashboard,
        )

        def mount_dash(app: FastAPI, path: str, dash_app: Dash):
            """Monte proprement un dashboard Dash sous FastAPI."""
            app.mount(path, WSGIMiddleware(dash_app.server))
            logger.info(f"📈 Dashboard monté sur {path}")

        # --- Dashboard Overview ---
        dash_overview = Dash(
            __name__,
            requests_pathname_prefix="/dashboard/overview/",
            suppress_callback_exceptions=True,
        )
        dashboard_overview.register_layout(dash_overview)
        mount_dash(app, "/dashboard/overview", dash_overview)

        # --- Dashboard Sales ---
        dash_sales = Dash(
            __name__,
            requests_pathname_prefix="/dashboard/sales/",
            suppress_callback_exceptions=True,
        )
        sales_dashboard.register_layout(dash_sales)
        mount_dash(app, "/dashboard/sales", dash_sales)

        # --- Dashboard Pipeline ---
        dash_pipeline = Dash(
            __name__,
            requests_pathname_prefix="/dashboard/pipeline/",
            suppress_callback_exceptions=True,
        )
        pipeline_dashboard.register_layout(dash_pipeline)
        mount_dash(app, "/dashboard/pipeline", dash_pipeline)

        # --- Dashboard Monitoring ---
        dash_monitor = Dash(
            __name__,
            requests_pathname_prefix="/dashboard/monitoring/",
            suppress_callback_exceptions=True,
        )
        monitoring_dashboard.register_layout(dash_monitor)
        mount_dash(app, "/dashboard/monitoring", dash_monitor)

        app.state.dash_mounted = True
        logger.info("✅ Initialisation unique des dashboards Dash terminée.")
    except Exception as e:
        logger.warning(f"⚠️ Dashboards non montés (module manquant ou erreur d'init) : {e}")

# ============================================================
# 🧩 Import global des modèles ORM
# ============================================================
try:
    from backend.models import *  # noqa: F401,F403
    logger.info("🧠 Tous les modèles ORM chargés avec succès.")
except Exception as e:
    logger.warning(f"⚠️ Impossible de charger les modèles ORM : {e}")

# ============================================================
# 🏁 Endpoints utilitaires
# ============================================================
@app.get("/health")
def health():
    """Vérifie la disponibilité du backend."""
    return {"status": "ok", "service": "Délice’Go API", "version": "10.1"}

@app.get("/")
def root():
    """Point d’entrée principal."""
    return {
        "status": "ok",
        "message": "Délice’Go backend running 🚀",
        "version": "10.1-delicego-stable",
        "routes": {
            "internal": "/api/internal/*",
            "public": "/api/public/*",
            "dashboards": "/dashboard/*",
        },
    }
