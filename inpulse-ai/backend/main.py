from fastapi import FastAPI
from core.settings import settings
from routers import auth, dashboard, suppliers  # imports corrects

app = FastAPI(title=settings.APP_NAME)

# Routers
app.include_router(auth.router)
app.include_router(dashboard.router)
app.include_router(suppliers.router)

@app.get("/")
def root():
    return {"status": "ok", "app": settings.APP_NAME}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
