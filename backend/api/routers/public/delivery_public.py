from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.db import get_db
from backend.models import DeliverySlot

router = APIRouter(prefix="/delivery", tags=["delivery"])

@router.get("/slots", summary="Lister les créneaux disponibles")
def list_delivery_slots(db: Session = Depends(get_db)):
    slots = db.query(DeliverySlot).order_by(DeliverySlot.start_time).all()
    return [
        {
            "id": s.id,
            "start_time": s.start_time.isoformat(),
            "end_time": s.end_time.isoformat(),
            "is_available": s.is_available,
        }
        for s in slots
    ]
