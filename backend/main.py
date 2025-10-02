import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

# DB
from backend.db.database import init_db

# Routers
from backend.routers import auth, sales, suppliers, forecast, dashboard

# Charger variables d'environnement
load_dotenv()

# App FastAPI
app = FastAPI(
    title="Inpulse AI Clone",
    description="Backend API for sales forecasting and supplier management",
    version="0.1.0"
)

# Middleware CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # TODO: restreindre en prod
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/auth", tags=["Auth"])
app.include_router(sales.router, prefix="/sales", tags=["Sales"])
app.include_router(suppliers.router, prefix="/suppliers", tags=["Suppliers"])
app.include_router(forecast.router, prefix="/forecast", tags=["Forecast"])
app.include_router(dashboard.router, prefix="/dashboard", tags=["Dashboard"])

# Events
@app.on_event("startup")
async def startup_event():
    """Init DB + jobs"""
    init_db()
    print("✅ Application démarrée et DB initialisée.")

@app.on_event("shutdown")
async def shutdown_event():
    """Nettoyage si besoin"""
    print("🛑 Application arrêtée.")

# Healthcheck
@app.get("/ping")
async def ping():
    return {"status": "ok", "message": "pong"}

@app.get("/status")
async def status():
    return {
        "app": "Inpulse AI Clone",
        "version": "0.1.0",
        "db_url": os.getenv("DATABASE_URL", "not-set")
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=True)
