# backend/routers/sales.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func, text
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

from db import SessionLocal
from backend.models.sales import Sale
from backend.models.menu_item import MenuItem
from backend.models.orders import Order
from backend.models.order_items import OrderItem

router = APIRouter(
    prefix="/sales",
    tags=["Sales"]
)

# --- Dépendance DB ---
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# === Schemas ===
class SaleIn(BaseModel):
    order_id: int
    menu_item_id: int
    quantity: int
    total: float
    order_date: datetime = datetime.utcnow()

class SaleOut(BaseModel):
    id: int
    order_id: int
    menu_item_id: int
    quantity: int
    total: float
    order_date: datetime

    class Config:
        orm_mode = True


# === Endpoints ===

@router.post("/", response_model=SaleOut)
def add_sale(sale: SaleIn, db: Session = Depends(get_db)):
    """
    Ajoute une nouvelle vente dans la table `sales`.
    """
    # Vérifier que le menu_item existe
    menu_item = db.query(MenuItem).filter(MenuItem.id == sale.menu_item_id).first()
    if not menu_item:
        raise HTTPException(status_code=404, detail="Menu item introuvable")

    # Créer l’entrée
    new_sale = Sale(
        order_id=sale.order_id,
        menu_item_id=sale.menu_item_id,
        quantity=sale.quantity,
        total=sale.total,
        order_date=sale.order_date,
    )
    db.add(new_sale)
    db.commit()
    db.refresh(new_sale)

    return new_sale


@router.get("/", response_model=List[SaleOut])
def get_sales(menu_item_id: Optional[int] = None, db: Session = Depends(get_db)):
    """
    Retourne les ventes en base (optionnel : filtrer par produit).
    """
    query = db.query(Sale)
    if menu_item_id:
        query = query.filter(Sale.menu_item_id == menu_item_id)
    return query.order_by(Sale.order_date.desc()).all()


@router.get("/daily")
def get_daily_sales(db: Session = Depends(get_db)):
    """
    Retourne les ventes agrégées par jour (CA + quantités).
    """
    rows = (
        db.query(
            func.date(Sale.order_date).label("date"),
            func.sum(Sale.total).label("revenue"),
            func.sum(Sale.quantity).label("units"),
        )
        .group_by(func.date(Sale.order_date))
        .order_by(func.date(Sale.order_date))
        .all()
    )

    return [
        {"date": str(row.date), "revenue": float(row.revenue or 0), "units": int(row.units or 0)}
        for row in rows
    ]


@router.delete("/")
def clear_sales(db: Session = Depends(get_db)):
    """
    Supprime toutes les ventes (⚠️ utile uniquement en dev/tests).
    """
    deleted = db.query(Sale).delete()
    db.commit()
    return {"status": "success", "deleted": deleted}
