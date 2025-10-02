from fastapi import FastAPI
from core.settings import settings
from routers import dashboard, auth

# Initialisation de l'app FastAPI
app = FastAPI(title=settings.APP_NAME)

# Inclusion des routes
app.include_router(auth.router)       # Authentification (seed admin, login)
app.include_router(dashboard.router)  # Dashboard (KPI, suppliers, etc.)

# Route racine (ping)
@app.get("/")
def root():
    return {"status": "ok", "app": settings.APP_NAME}
