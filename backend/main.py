#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🚀 Inpulse-AI Clone - Application principale (Phase 7 Stable)
------------------------------------------------------------
Fusion FastAPI + Dash pour servir :
 - L’API REST (prévisions, pipeline, dashboard)
 - Les dashboards interactifs Plotly Dash
============================================================
"""

import os
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from dash import Dash
from starlette.middleware.wsgi import WSGIMiddleware
from flask import Flask  # Dash requiert un serveur Flask

# === Imports internes ===
from backend.api.routers import (
    forecasts,
    forecasts_stats,
    dashboard,
    pipeline,
    pipeline_stats,
)
from backend.dashboards import (
    sales_dashboard,
    pipeline_dashboard,
    dashboard_overview,
)

# ============================================================
# 🔧 Chargement de l’environnement
# ============================================================
BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(BACKEND_DIR)

env_loaded = None
for path in (
    os.path.join(BACKEND_DIR, ".env"),
    os.path.join(PROJECT_DIR, ".env"),
):
    if os.path.exists(path):
        load_dotenv(path)
        env_loaded = path
        break

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

if env_loaded:
    logging.info(f"🔎 Variables d’environnement chargées depuis : {env_loaded}")
else:
    logging.info("⚠️ Aucun .env trouvé, utilisation des variables système.")

# ============================================================
# ⚙️ Création de l’application FastAPI
# ============================================================
app = FastAPI(
    title="Inpulse-AI Clone API",
    description="API REST + Dashboards (prévisions de ventes et monitoring pipeline)",
    version="1.0-stable",
)

# ============================================================
# 🌍 CORS
# ============================================================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================================
# 🧩 Enregistrement des routes API REST (immédiat)
# ============================================================
# ✅ Ces includes doivent être faits directement ici (pas dans startup)
app.include_router(forecasts.router,       prefix="/api/forecasts", tags=["Forecasts"])
app.include_router(forecasts_stats.router, prefix="/api/forecasts", tags=["Forecasts Stats"])
app.include_router(dashboard.router,       prefix="/api/dashboard", tags=["Dashboard"])
app.include_router(pipeline.router,        prefix="/api/pipeline",  tags=["Pipeline"])
app.include_router(pipeline_stats.router,  prefix="/api/pipeline",  tags=["Pipeline Stats"])

# ============================================================
# 📊 Dashboards Plotly Dash
# ============================================================
def init_dash(app: FastAPI) -> None:
    """Monte les applications Dash sur FastAPI via Flask + WSGI."""
    dash_apps = []
    assets_dir = os.path.join(BACKEND_DIR, "assets")
    os.makedirs(assets_dir, exist_ok=True)

    # Flask Wrappers
    flask_overview = Flask("dashboard_overview")
    flask_sales = Flask("sales_dashboard")
    flask_pipeline = Flask("pipeline_dashboard")

    # === Overview ===
    overview_dash = Dash(
        __name__,
        server=flask_overview,
        routes_pathname_prefix="/",
        requests_pathname_prefix="/dashboard/overview/",
        assets_folder=assets_dir,
        serve_locally=True,
        suppress_callback_exceptions=True,
        title="Inpulse-AI - Vue d’ensemble",
    )
    dashboard_overview.layout(overview_dash)
    app.mount("/dashboard/overview", WSGIMiddleware(flask_overview))
    dash_apps.append("overview")

    # === Sales ===
    sales_dash = Dash(
        __name__,
        server=flask_sales,
        routes_pathname_prefix="/",
        requests_pathname_prefix="/dashboard/sales/",
        assets_folder=assets_dir,
        serve_locally=True,
        suppress_callback_exceptions=True,
        title="Inpulse-AI - Ventes & Prévisions",
    )
    sales_dashboard.layout(sales_dash)
    app.mount("/dashboard/sales", WSGIMiddleware(flask_sales))
    dash_apps.append("sales")

    # === Pipeline ===
    pipeline_dash = Dash(
        __name__,
        server=flask_pipeline,
        routes_pathname_prefix="/",
        requests_pathname_prefix="/dashboard/pipeline/",
        assets_folder=assets_dir,
        serve_locally=True,
        suppress_callback_exceptions=True,
        title="Inpulse-AI - Suivi du pipeline",
    )
    pipeline_dashboard.layout(pipeline_dash)
    app.mount("/dashboard/pipeline", WSGIMiddleware(flask_pipeline))
    dash_apps.append("pipeline")

    logging.info(f"✅ Dash apps montées : {dash_apps}")

# ============================================================
# 🌐 Meta endpoints
# ============================================================
@app.get("/", tags=["Meta"])
def root():
    return {
        "app": "Inpulse-AI Clone",
        "status": "ok",
        "docs": "/docs",
        "version": "1.0-stable",
        "apis": [
            "/api/dashboard",
            "/api/forecasts",
            "/api/pipeline",
        ],
        "dashboards": [
            "/dashboard/overview/",
            "/dashboard/sales/",
            "/dashboard/pipeline/",
        ],
    }

@app.get("/healthz", tags=["Meta"])
def healthz():
    return {"status": "ok", "message": "Backend opérationnel"}

# ============================================================
# 🚀 Startup Event
# ============================================================
@app.on_event("startup")
async def on_startup():
    logging.info("🔗 Initialisation des dashboards Plotly Dash...")
    init_dash(app)
    logging.info("✅ Application prête : API + Dashboards")

# ============================================================
# 🧠 Entrée principale
# ============================================================
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=True)
