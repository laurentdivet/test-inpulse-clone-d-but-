from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import date
from backend.db import get_db
from backend.models.delivery_slot import DeliverySlot

router = APIRouter(prefix="/api/public/delivery_slots", tags=["Delivery Slots"])

@router.get("/")
def list_slots(db: Session = Depends(get_db), target_date: date = date.today()):
    return db.query(DeliverySlot).filter(DeliverySlot.date == target_date, DeliverySlot.available == True).all()
