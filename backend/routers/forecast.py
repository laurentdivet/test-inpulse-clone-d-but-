from fastapi import APIRouter
from services.forecasting import forecast_sales   # ✅ chemin relatif

router = APIRouter()

@router.get("/")
def forecast():
    return forecast_sales()
