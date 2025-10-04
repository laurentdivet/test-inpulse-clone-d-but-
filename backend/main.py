# backend/main.py
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

# === Chargement de l'environnement ===
load_dotenv()

# === Import DB ===
# ✅ main.py est dans le dossier backend → import direct sans “backend.”
from db import Base, engine

# === Import Routers ===
from api.routers import (
    auth,
    sales,
    suppliers,
    forecast,
    dashboard,
    admin,
    purchase_reco,  # ✅ si tu veux intégrer le calcul des besoins
)

# === Création des tables (dev only) ===
# ⚠️ En production, Alembic gère les migrations
Base.metadata.create_all(bind=engine)

# === Initialisation FastAPI ===
app = FastAPI(
    title="Inpulse AI Clone",
    description="Backend API for sales forecasting and supplier management",
    version="1.0.0",
)

# === Middleware CORS ===
allowed_origins = os.getenv("CORS_ORIGINS", "*")
origins = [origin.strip() for origin in allowed_origins.split(",")] if allowed_origins else ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# === Inclusion des routers ===
app.include_router(auth.router, prefix="/auth", tags=["Auth"])
app.include_router(sales.router, prefix="/sales", tags=["Sales"])
app.include_router(suppliers.router, prefix="/suppliers", tags=["Suppliers"])
app.include_router(forecast.router, prefix="/forecast", tags=["Forecast"])
app.include_router(dashboard.router, prefix="/dashboard", tags=["Dashboard"])
app.include_router(admin.router, prefix="/admin", tags=["Admin"])
app.include_router(purchase_reco.router, prefix="/purchase", tags=["PurchaseReco"])

# === Events ===
@app.on_event("startup")
async def startup_event():
    print("✅ Application démarrée et base de données initialisée.")

@app.on_event("shutdown")
async def shutdown_event():
    print("🛑 Application arrêtée proprement.")

# === Healthcheck ===
@app.get("/ping")
async def ping():
    return {"status": "ok", "message": "pong"}

# === Status général ===
@app.get("/status")
async def status():
    return {
        "app": "Inpulse AI Clone",
        "version": "1.0.0",
        "database": os.getenv("DB_NAME", "not-set"),
        "env": os.getenv("ENV", "development"),
    }

# === Lancement local ===
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",   # ✅ tu lances depuis le dossier backend directement
        host="0.0.0.0",
        port=int(os.getenv("PORT", 8000)),
        reload=True,  # ⚠️ à désactiver en production
    )
