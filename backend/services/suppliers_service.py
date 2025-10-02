from sqlalchemy.orm import Session
from backend.db.models.suppliers import Supplier

def list_suppliers(db: Session):
    """Retourne tous les fournisseurs"""
    return db.query(Supplier).all()
