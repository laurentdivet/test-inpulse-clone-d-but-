#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🚀 Inpulse-AI Clone – Main Application (Phase 10.0 Stable)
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
logger.info(f"🔎 Variables d’environnement chargées depuis : {dotenv_path if os.path.exists(dotenv_path) else '(aucun .env trouvé)'}")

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
    title="Inpulse-AI Clone",
    version="10.0-internal-public-ready",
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
# IMPORTANT :
# Chaque routeur définit déjà son propre prefix :
#   - Internal :  prefix="/api/internal/xxx"
#   - Public   :  prefix="/api/public/xxx"
# => On NE rajoute PAS de prefix ici, sinon on obtient /api/internal/api/internal/...
# ============================================================

# === INTERNAL (modules back-office) ===
try:
    from backend.api.internal.routers import dashboard
    app.include_router(dashboard.router)  # ⬅️ pas de prefix ajouté ici
    logger.info("✅ Module INTERNAL 'dashboard' monté avec succès (le routeur gère son prefix).")
except Exception as e:
    logger.warning(f"⚠️ Impossible de charger le module INTERNAL 'dashboard' : {e}")

# Autres modules INTERNAL optionnels
for module_name in ["forecasts", "forecasts_stats", "pipeline", "pipeline_stats", "monitoring"]:
    try:
        mod = __import__(f"backend.api.internal.routers.{module_name}", fromlist=["router"])
        app.include_router(mod.router)  # ⬅️ pas de prefix ajouté ici
        logger.info(f"✅ Module INTERNAL '{module_name}' monté avec succès (le routeur gère son prefix).")
    except Exception as e:
        logger.info(f"ℹ️ Module INTERNAL '{module_name}' absent ou ignoré : {e}")

# === PUBLIC (Espace Client : menus, commandes, livraisons) ===
for module_name in ["menu", "customers", "delivery_slots", "orders_client"]:
    try:
        mod = __import__(f"backend.api.public.{module_name}", fromlist=["router"])
        app.include_router(mod.router)  # ⬅️ pas de prefix ajouté ici
        logger.info(f"✅ Module PUBLIC '{module_name}' chargé avec succès (le routeur gère son prefix).")
    except Exception as e:
        logger.info(f"ℹ️ Module PUBLIC '{module_name}' absent ou ignoré : {e}")

# ============================================================
# 📊 Dashboards – Initialisation unique
# ============================================================
# Astuce pour éviter un double-montage avec le reloader d'Uvicorn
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
# 🏁 Endpoints utilitaires
# ============================================================
@app.get("/health")
def health():
    """Vérifie la disponibilité du backend."""
    return {"status": "ok", "service": "Inpulse-AI Clone"}

@app.get("/")
def root():
    """Point d’entrée principal."""
    return {
        "status": "ok",
        "message": "Inpulse-AI Clone backend running 🚀",
        "version": "10.0-internal-public-ready",
        "routes": {
            "internal": "/api/internal/*",
            "public": "/api/public/*",
            "dashboards": "/dashboard/*",
        },
    }
