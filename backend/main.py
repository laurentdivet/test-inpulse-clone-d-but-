#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🚀 Inpulse-AI Clone – Main Application (Phase 10.0 internal/public ready)
------------------------------------------------------------
Fusion FastAPI + Dash :
 - API REST (prévisions, pipeline, monitoring, espace client)
 - Dashboards Plotly Dash
 - Séparation claire Internal / Public
 - Initialisation unique (évite effet stroboscopique)
============================================================
"""

import os
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.wsgi import WSGIMiddleware
from dotenv import load_dotenv
from dash import Dash
from backend.api.routers.public import router as public_router app.include_router(public_router)

# ============================================================
# ⚙️ Initialisation & environnement
# ============================================================
load_dotenv()
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

logger.info(f"🔎 Variables d’environnement chargées depuis : {os.path.abspath('.env')}")

# Connexion base
from backend.db import init_db
init_db()
logger.info("✅ Connexion à la base réussie.")

# ============================================================
# 🚀 Application FastAPI
# ============================================================
app = FastAPI(
    title="Inpulse-AI Clone",
    version="10.0-internal-public-ready",
    description="Backend unifié avec séparation Internal / Public + Dashboards intégrés"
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

# === INTERNAL (modules internes / backoffice) ===
from backend.api.internal import (
    dashboard,
    forecasts,
    forecasts_stats,
    pipeline,
    pipeline_stats,
    monitoring,
)

# Modules internes additionnels (hérités de l'ancienne structure)
from backend.api.internal.routers import (
    admin,
    alerts,
    auth,
    forecast,
    inventory,
    purchase_reco,
    purchases,
    sales,
    suppliers,
    user,
)

# Inclusion des routes internes
app.include_router(admin.router)
app.include_router(alerts.router)
app.include_router(auth.router)
app.include_router(forecast.router)
app.include_router(inventory.router)
app.include_router(purchase_reco.router)
app.include_router(purchases.router)
app.include_router(sales.router)
app.include_router(suppliers.router)
app.include_router(user.router)

# Nouveaux modules internes (pipeline, dashboards, monitoring)
app.include_router(dashboard.router)
app.include_router(forecasts.router)
app.include_router(forecasts_stats.router)
app.include_router(pipeline.router)
app.include_router(pipeline_stats.router)
app.include_router(monitoring.router)

# === PUBLIC (Espace Client) ===
from backend.api.public import menu, customers, delivery_slots, orders_client

app.include_router(menu.router)
app.include_router(customers.router)
app.include_router(delivery_slots.router)
app.include_router(orders_client.router)

# ============================================================
# 📊 DASHBOARDS - Initialisation unique
# ============================================================
from backend.dashboards import (
    dashboard_overview,
    sales_dashboard,
    pipeline_dashboard,
    monitoring_dashboard,
)

logger.info("✅ Initialisation unique des dashboards Dash")

def mount_dash(app, path: str, dash_app):
    """Monte proprement un dashboard Dash sous un chemin FastAPI."""
    app.mount(path, WSGIMiddleware(dash_app.server))

# --- Dashboard Overview ---
dash_overview = Dash(__name__, requests_pathname_prefix="/dashboard/overview/")
dashboard_overview.register_layout(dash_overview)
mount_dash(app, "/dashboard/overview", dash_overview)

# --- Dashboard Sales ---
dash_sales = Dash(__name__, requests_pathname_prefix="/dashboard/sales/")
sales_dashboard.register_layout(dash_sales)
mount_dash(app, "/dashboard/sales", dash_sales)

# --- Dashboard Pipeline ---
dash_pipeline = Dash(__name__, requests_pathname_prefix="/dashboard/pipeline/")
pipeline_dashboard.register_layout(dash_pipeline)
mount_dash(app, "/dashboard/pipeline", dash_pipeline)

# --- Dashboard Monitoring ---
dash_monitor = Dash(__name__, requests_pathname_prefix="/dashboard/monitoring/")
monitoring_dashboard.register_layout(dash_monitor)
mount_dash(app, "/dashboard/monitoring", dash_monitor)

# ============================================================
# 🏁 ENDPOINT RACINE
# ============================================================
@app.get("/")
def root():
    return {
        "status": "ok",
        "message": "Inpulse-AI Clone backend running 🚀",
        "version": "10.0-internal-public-ready",
        "routes": {
            "internal": "/api/internal/*",
            "public": "/api/public/*",
            "dashboards": "/dashboard/*"
        }
    }
