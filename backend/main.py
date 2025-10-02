from fastapi import FastAPI
from core.settings import settings
from routers import auth, dashboard, suppliers, inventory

app = FastAPI(title=settings.APP_NAME)

# Inclure les routers
app.include_router(auth.router)
app.include_router(dashboard.router)
app.include_router(suppliers.router)
app.include_router(inventory.router)

@app.get("/")
def root():
    return {"status": "ok", "app": settings.APP_NAME}
