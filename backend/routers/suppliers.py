from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.db.database import get_db
from backend.services.suppliers_service import list_suppliers

router = APIRouter()

@router.get("/")
def get_suppliers(db: Session = Depends(get_db)):
    """Retourne la liste des fournisseurs"""
    return list_suppliers(db)
