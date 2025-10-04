import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

# DB init
from .db import Base, engine

# Routers
from .api.routers import auth, sales, suppliers, forecast, dashboard, admin

# Charger les variables d'environnement (.env)
load_dotenv()

# --- Création des tables si elles n’existent pas encore (dev only) ---
# ⚠️ En prod, on utilise Alembic pour gérer les migrations
Base.metadata.create_all(bind=engine)

# --- Initialisation FastAPI ---
app = FastAPI(
    title="Inpulse AI Clone",
    description="Backend API for sales forecasting and supplier management",
    version="0.1.0",
)

# --- Middleware CORS ---
allowed_origins = os.getenv("CORS_ORIGINS", "*")
if allowed_origins:
    origins = [origin.strip() for origin in allowed_origins.split(",")]
else:
    origins = ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Inclusion des routers ---
app.include_router(auth.router, prefix="/auth", tags=["Auth"])
app.include_router(sales.router, prefix="/sales", tags=["Sales"])
app.include_router(suppliers.router, prefix="/suppliers", tags=["Suppliers"])
app.include_router(forecast.router, prefix="/forecast", tags=["Forecast"])
app.include_router(dashboard.router, prefix="/dashboard", tags=["Dashboard"])
app.include_router(admin.router, prefix="/admin", tags=["Admin"])  # ✅ admin actif

# --- Events ---
@app.on_event("startup")
async def startup_event():
    print("✅ Application démarrée et DB initialisée.")

@app.on_event("shutdown")
async def shutdown_event():
    print("🛑 Application arrêtée.")

# --- Healthcheck simple ---
@app.get("/ping")
async def ping():
    return {"status": "ok", "message": "pong"}

# --- Endpoint d’état global ---
@app.get("/status")
async def status():
    return {
        "app": "Inpulse AI Clone",
        "version": "0.1.0",
        "db_url": os.getenv("DATABASE_URL", "not-set"),
    }

# --- Lancement serveur (dev only) ---
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "backend.main:app",   # ⚠️ chemin complet (backend.main) si tu lances depuis la racine du projet
        host="0.0.0.0",
        port=int(os.getenv("PORT", 8000)),
        reload=True,  # ⚠️ à désactiver en prod
    )
