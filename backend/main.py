#!/usr/bin/env python3
# ============================================================
# 🌐 backend/main.py — Point d’entrée FastAPI principal
# ============================================================

import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

# === Chargement de l'environnement (.env racine ou backend) ===
dotenv_backend = os.path.join(os.path.dirname(__file__), ".env")
dotenv_root = os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env")
if os.path.exists(dotenv_backend):
    load_dotenv(dotenv_backend)
elif os.path.exists(dotenv_root):
    load_dotenv(dotenv_root)

# === Import DB ===
# ✅ main.py est dans backend → import direct sans “backend.”
from db import Base, engine

# === Création des tables (dev uniquement) ===
# ⚠️ En production, Alembic gère les migrations
try:
    Base.metadata.create_all(bind=engine)
except Exception as e:
    print(f"⚠️ Impossible de créer les tables (Alembic gère en prod) : {e}")

# === Import Routers ===
from api.routers import (
    auth,
    sales,
    suppliers,
    forecast,
    dashboard,
    admin,
    purchase_reco,   # 💡 Calcul automatique des besoins fournisseurs
)
from api.routes.pipeline import router as pipeline_router  # ✅ API Pipeline complet

# === Import Scheduler ===
from services.scheduler import start_scheduler

# ============================================================
# 🚀 Initialisation de l’application FastAPI
# ============================================================
app = FastAPI(
    title="Inpulse AI Clone",
    description="Backend API pour prévision des ventes, gestion fournisseurs et automatisation Inpulse-style.",
    version="1.0.0",
)

# ============================================================
# 🔒 Middleware CORS
# ============================================================
allowed_origins = os.getenv("CORS_ORIGINS", "*")
origins = [origin.strip() for origin in allowed_origins.split(",")] if allowed_origins else ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================================
# 🧩 Inclusion des Routers
# ============================================================
app.include_router(auth.router, prefix="/auth", tags=["Auth"])
app.include_router(sales.router, prefix="/sales", tags=["Sales"])
app.include_router(suppliers.router, prefix="/suppliers", tags=["Suppliers"])
app.include_router(forecast.router, prefix="/forecast", tags=["Forecast"])
app.include_router(dashboard.router, prefix="/dashboard", tags=["Dashboard"])
app.include_router(admin.router, prefix="/admin", tags=["Admin"])
app.include_router(purchase_reco.router, prefix="/purchase", tags=["PurchaseReco"])
app.include_router(pipeline_router, prefix="/pipeline", tags=["Pipeline"])  # ✅ ajout pipeline API

# ============================================================
# ⚙️ Événements d’application
# ============================================================
@app.on_event("startup")
async def startup_event():
    print("✅ Application FastAPI démarrée.")
    try:
        start_scheduler()
        print("🕒 Scheduler de pipeline lancé avec succès.")
    except Exception as e:
        print(f"⚠️ Scheduler non démarré : {e}")

@app.on_event("shutdown")
async def shutdown_event():
    print("🛑 Application arrêtée proprement.")

# ============================================================
# 🩺 Endpoints généraux
# ============================================================
@app.get("/ping", tags=["Health"])
async def ping():
    """Endpoint de test rapide (ping/pong)."""
    return {"status": "ok", "message": "pong"}

@app.get("/status", tags=["Health"])
async def status():
    """Retourne les informations de statut global."""
    return {
        "app": "Inpulse AI Clone",
        "version": "1.0.0",
        "database": os.getenv("DB_NAME", "not-set"),
        "environment": os.getenv("ENV", "development"),
        "scheduler_enabled": True,
    }

# ============================================================
# ▶️ Lancement local (dev only)
# ============================================================
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",            # ✅ lancer depuis le dossier backend
        host="0.0.0.0",
        port=int(os.getenv("PORT", 8000)),
        reload=True,           # ⚠️ à désactiver en production
    )
