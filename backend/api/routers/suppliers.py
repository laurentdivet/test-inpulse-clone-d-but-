# backend/routers/suppliers.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List
from datetime import datetime

from db import SessionLocal
from models.suppliers import Supplier
from models.supplier_orders import SupplierOrder
from models.supplier_items import SupplierItem
from models.inventory import InventoryItem

router = APIRouter(
    prefix="/suppliers",
    tags=["Suppliers"]
)

# --- Dépendance DB ---
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# === Schemas ===
class SupplierBase(BaseModel):
    name: str
    email: str = None
    phone: str = None

class SupplierOut(SupplierBase):
    id: int
    class Config:
        orm_mode = True

class SupplierOrderCreate(BaseModel):
    supplier_id: int
    total_amount: float

class SupplierOrderOut(BaseModel):
    id: int
    supplier_id: int
    total_amount: float
    status: str
    created_at: datetime
    class Config:
        orm_mode = True

class SupplierItemCreate(BaseModel):
    supplier_id: int
    inventory_item_id: int
    price: float

class SupplierItemOut(BaseModel):
    id: int
    supplier_id: int
    inventory_item_id: int
    price: float
    class Config:
        orm_mode = True


# === Endpoints ===

# --- Fournisseurs ---
@router.post("/", response_model=SupplierOut)
def create_supplier(supplier: SupplierBase, db: Session = Depends(get_db)):
    """
    Ajoute un nouveau fournisseur.
    """
    existing = db.query(Supplier).filter(Supplier.name == supplier.name).first()
    if existing:
        raise HTTPException(status_code=400, detail="Fournisseur déjà existant")

    new_supplier = Supplier(**supplier.dict())
    db.add(new_supplier)
    db.commit()
    db.refresh(new_supplier)
    return new_supplier


@router.get("/", response_model=List[SupplierOut])
def list_suppliers(db: Session = Depends(get_db)):
    """
    Liste tous les fournisseurs.
    """
    return db.query(Supplier).all()


# --- Commandes fournisseurs ---
@router.post("/orders", response_model=SupplierOrderOut)
def create_supplier_order(order: SupplierOrderCreate, db: Session = Depends(get_db)):
    """
    Crée une commande fournisseur.
    """
    supplier = db.query(Supplier).filter(Supplier.id == order.supplier_id).first()
    if not supplier:
        raise HTTPException(status_code=404, detail="Fournisseur introuvable")

    new_order = SupplierOrder(
        supplier_id=order.supplier_id,
        total_amount=order.total_amount,
        status="pending",
        created_at=datetime.utcnow()
    )
    db.add(new_order)
    db.commit()
    db.refresh(new_order)
    return new_order


@router.get("/orders", response_model=List[SupplierOrderOut])
def list_supplier_orders(db: Session = Depends(get_db)):
    """
    Liste toutes les commandes fournisseurs.
    """
    return db.query(SupplierOrder).order_by(SupplierOrder.created_at.desc()).all()


# --- Produits liés à un fournisseur ---
@router.post("/items", response_model=SupplierItemOut)
def link_supplier_item(item: SupplierItemCreate, db: Session = Depends(get_db)):
    """
    Lie un produit du stock à un fournisseur avec un prix spécifique.
    """
    supplier = db.query(Supplier).filter(Supplier.id == item.supplier_id).first()
    inventory_item = db.query(InventoryItem).filter(InventoryItem.id == item.inventory_item_id).first()

    if not supplier:
        raise HTTPException(status_code=404, detail="Fournisseur introuvable")
    if not inventory_item:
        raise HTTPException(status_code=404, detail="Produit introuvable")

    existing = db.query(SupplierItem).filter_by(
        supplier_id=item.supplier_id,
        inventory_item_id=item.inventory_item_id
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Lien fournisseur-produit déjà existant")

    new_link = SupplierItem(**item.dict())
    db.add(new_link)
    db.commit()
    db.refresh(new_link)
    return new_link


@router.get("/{supplier_id}/items", response_model=List[SupplierItemOut])
def get_supplier_items(supplier_id: int, db: Session = Depends(get_db)):
    """
    Retourne les produits liés à un fournisseur.
    """
    supplier = db.query(Supplier).filter(Supplier.id == supplier_id).first()
    if not supplier:
        raise HTTPException(status_code=404, detail="Fournisseur introuvable")

    return db.query(SupplierItem).filter(SupplierItem.supplier_id == supplier_id).all()
