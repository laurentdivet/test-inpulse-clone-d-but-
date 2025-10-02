from fastapi import APIRouter
from backend.services.forecasting import forecast_sales

router = APIRouter()

@router.get("/")
def forecast():
    return forecast_sales()
