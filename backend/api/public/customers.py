from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.db import get_db
from backend.models.customer import Customer

router = APIRouter(prefix="/api/public/customers", tags=["Customers"])

@router.post("/")
def register_customer(first_name: str, last_name: str, email: str, db: Session = Depends(get_db)):
    existing = db.query(Customer).filter_by(email=email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Un client avec cet email existe déjà.")
    customer = Customer(first_name=first_name, last_name=last_name, email=email)
    db.add(customer)
    db.commit()
    db.refresh(customer)
    return {"message": "Compte créé avec succès", "customer": customer}
