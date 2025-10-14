# backend/routers/forecast.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text
from pydantic import BaseModel
from typing import List
from datetime import datetime, timedelta

from db import SessionLocal
from backend.models.sales_forecast import SalesForecast
from backend.models.menu_item import MenuItem

# (si tu veux brancher un vrai modèle ML : XGBoost)
import pandas as pd
import numpy as np
import xgboost as xgb

router = APIRouter(
    prefix="/forecast",
    tags=["Forecast"]
)

# --- Dépendance DB ---
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# === Schemas ===
class ForecastRequest(BaseModel):
    horizon: int = 7  # nb de jours à prévoir (par défaut 7)
    menu_item_id: int = None  # facultatif → toutes les ventes ou un produit spécifique

class ForecastOut(BaseModel):
    date: datetime
    menu_item_id: int
    predicted_sales: float
    horizon: int

    class Config:
        orm_mode = True


# === Générateur de prévisions factice (mock) ===
def generate_forecast(menu_item_id: int, horizon: int):
    """
    Génère des prévisions factices avec une légère saisonnalité
    (à remplacer par un vrai modèle ML).
    """
    today = datetime.utcnow().date()
    preds = []
    for i in range(horizon):
        date = today + timedelta(days=i+1)
        base = 50 if menu_item_id else 200  # base : produit spécifique vs global
        noise = np.random.randint(-5, 5)
        seasonal = 10 * np.sin(i / 3.14)
        predicted = max(0, base + seasonal + noise)
        preds.append((date, predicted))
    return preds


# === Endpoints ===

@router.post("/", response_model=List[ForecastOut])
def create_forecast(req: ForecastRequest, db: Session = Depends(get_db)):
    """
    Crée une prévision de ventes pour un produit ou globalement (mock ou ML).
    Sauvegarde en base dans `sales_forecasts`.
    """
    # Vérifier si le produit existe
    if req.menu_item_id:
        menu_item = db.query(MenuItem).filter(MenuItem.id == req.menu_item_id).first()
        if not menu_item:
            raise HTTPException(status_code=404, detail="Menu item introuvable")

    preds = generate_forecast(req.menu_item_id, req.horizon)

    results = []
    for date, yhat in preds:
        forecast = SalesForecast(
            menu_item_id=req.menu_item_id if req.menu_item_id else 0,
            date=date,
            predicted_sales=float(yhat),
            horizon=req.horizon,
            created_at=datetime.utcnow(),
        )
        db.add(forecast)
        db.commit()
        db.refresh(forecast)
        results.append(forecast)

    return results


@router.get("/", response_model=List[ForecastOut])
def get_forecasts(menu_item_id: int = None, db: Session = Depends(get_db)):
    """
    Retourne les prévisions en base (facultatif : filtrer par produit).
    """
    query = db.query(SalesForecast)
    if menu_item_id:
        query = query.filter(SalesForecast.menu_item_id == menu_item_id)
    return query.order_by(SalesForecast.date).all()


@router.delete("/")
def clear_forecasts(db: Session = Depends(get_db)):
    """
    Supprime toutes les prévisions.
    """
    deleted = db.query(SalesForecast).delete()
    db.commit()
    return {"status": "success", "deleted": deleted}
