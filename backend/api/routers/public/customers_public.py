from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.db import get_db
from backend.models import Customer

router = APIRouter(prefix="/customers", tags=["customers"])

@router.post("/", summary="Créer un nouveau client")
def create_customer(payload: dict, db: Session = Depends(get_db)):
    email = payload.get("email")
    if db.query(Customer).filter_by(email=email).first():
        raise HTTPException(status_code=400, detail="Client déjà existant.")
    new_customer = Customer(
        name=payload.get("name"),
        email=email,
        phone=payload.get("phone"),
        city=payload.get("city"),
        country=payload.get("country", "France"),
    )
    db.add(new_customer)
    db.commit()
    db.refresh(new_customer)
    return new_customer.as_dict()
