from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from db import SessionLocal               # ✅ corrigé
from models.supplier import Supplier

router = APIRouter(prefix="/suppliers", tags=["suppliers"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/")
def get_suppliers(db: Session = Depends(get_db)):
    rows = db.query(Supplier).all()
    return [
        {"id": s.id, "name": s.name, "email": s.email, "phone": s.phone}
        for s in rows
    ]

@router.post("/")
def create_supplier(name: str, email: str = None, phone: str = None, db: Session = Depends(get_db)):
    s = Supplier(name=name, email=email, phone=phone)
    db.add(s)
    db.commit()
    db.refresh(s)
    return {"id": s.id, "name": s.name, "email": s.email, "phone": s.phone}

@router.put("/{supplier_id}")
def update_supplier(supplier_id: int, name: str = None, email: str = None, phone: str = None, db: Session = Depends(get_db)):
    s = db.query(Supplier).filter(Supplier.id == supplier_id).first()
    if not s:
        raise HTTPException(404, "Fournisseur non trouvé")
    if name: s.name = name
    if email: s.email = email
    if phone: s.phone = phone
    db.commit()
    return {"id": s.id, "name": s.name, "email": s.email, "phone": s.phone}

@router.delete("/{supplier_id}")
def delete_supplier(supplier_id: int, db: Session = Depends(get_db)):
    s = db.query(Supplier).filter(Supplier.id == supplier_id).first()
    if not s:
        raise HTTPException(404, "Fournisseur non trouvé")
    db.delete(s)
    db.commit()
    return {"message": "Fournisseur supprimé"}
