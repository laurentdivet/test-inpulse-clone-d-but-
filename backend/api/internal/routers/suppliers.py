from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

from db import get_db
from backend.models.supplier import Supplier
from backend.models.supplier_orders import SupplierOrder
from backend.models.supplier_items import SupplierItem
from backend.models.inventory_items import InventoryItem  # ✅ nom corrigé pour cohérence

router = APIRouter(
    prefix="/suppliers",
    tags=["Suppliers"]
)

# ==========================================================
# 🔹 SCHEMAS Pydantic
# ==========================================================
class SupplierBase(BaseModel):
    name: str = Field(..., example="Boucherie Rungis")
    email: Optional[str] = Field(None, example="contact@boucherie-rungis.fr")
    phone: Optional[str] = Field(None, example="+33 1 23 45 67 89")


class SupplierOut(SupplierBase):
    id: int
    created_at: Optional[datetime] = None

    class Config:
        orm_mode = True


class SupplierOrderCreate(BaseModel):
    supplier_id: int
    total_amount: float = Field(..., gt=0, example=500.0)


class SupplierOrderOut(SupplierOrderCreate):
    id: int
    status: str
    created_at: datetime

    class Config:
        orm_mode = True


class SupplierItemCreate(BaseModel):
    supplier_id: int
    inventory_item_id: int
    price: float = Field(..., gt=0, example=3.45)


class SupplierItemOut(SupplierItemCreate):
    id: int

    class Config:
        orm_mode = True


# ==========================================================
# 🔹 ROUTES CRUD FOURNISSEURS
# ==========================================================
@router.post("/", response_model=SupplierOut, summary="Créer un fournisseur")
def create_supplier(supplier: SupplierBase, db: Session = Depends(get_db)):
    """
    Ajoute un nouveau fournisseur dans la base.
    """
    existing = db.query(Supplier).filter(Supplier.name == supplier.name).first()
    if existing:
        raise HTTPException(status_code=400, detail="Fournisseur déjà existant")

    try:
        new_supplier = Supplier(**supplier.dict())
        db.add(new_supplier)
        db.commit()
        db.refresh(new_supplier)
        return new_supplier
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Erreur SQL (create_supplier): {str(e)}")


@router.get("/", response_model=List[SupplierOut], summary="Lister les fournisseurs")
def list_suppliers(
    q: Optional[str] = Query(None, description="Filtrer par nom"),
    db: Session = Depends(get_db)
):
    """
    Liste tous les fournisseurs, avec option de filtre.
    """
    try:
        query = db.query(Supplier)
        if q:
            query = query.filter(Supplier.name.like(f"%{q}%"))
        return query.order_by(Supplier.name.asc()).all()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur SQL (list_suppliers): {str(e)}")


@router.get("/{supplier_id}", response_model=SupplierOut, summary="Obtenir un fournisseur")
def get_supplier(supplier_id: int, db: Session = Depends(get_db)):
    """
    Récupère un fournisseur par ID.
    """
    supplier = db.query(Supplier).filter(Supplier.id == supplier_id).first()
    if not supplier:
        raise HTTPException(status_code=404, detail="Fournisseur introuvable")
    return supplier


@router.delete("/{supplier_id}", summary="Supprimer un fournisseur")
def delete_supplier(supplier_id: int, db: Session = Depends(get_db)):
    """
    Supprime un fournisseur.
    """
    supplier = db.query(Supplier).filter(Supplier.id == supplier_id).first()
    if not supplier:
        raise HTTPException(status_code=404, detail="Fournisseur introuvable")

    try:
        db.delete(supplier)
        db.commit()
        return {"message": f"Fournisseur {supplier.name} supprimé avec succès."}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Erreur SQL (delete_supplier): {str(e)}")


# ==========================================================
# 🔹 COMMANDES FOURNISSEURS
# ==========================================================
@router.post("/orders", response_model=SupplierOrderOut, summary="Créer une commande fournisseur")
def create_supplier_order(order: SupplierOrderCreate, db: Session = Depends(get_db)):
    """
    Crée une commande fournisseur.
    """
    supplier = db.query(Supplier).filter(Supplier.id == order.supplier_id).first()
    if not supplier:
        raise HTTPException(status_code=404, detail="Fournisseur introuvable")

    try:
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
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Erreur SQL (create_supplier_order): {str(e)}")


@router.get("/orders", response_model=List[SupplierOrderOut], summary="Lister les commandes fournisseurs")
def list_supplier_orders(db: Session = Depends(get_db)):
    """
    Liste toutes les commandes fournisseurs triées par date décroissante.
    """
    try:
        return db.query(SupplierOrder).order_by(SupplierOrder.created_at.desc()).all()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur SQL (list_supplier_orders): {str(e)}")


# ==========================================================
# 🔹 PRODUITS LIÉS À UN FOURNISSEUR
# ==========================================================
@router.post("/items", response_model=SupplierItemOut, summary="Associer un produit à un fournisseur")
def link_supplier_item(item: SupplierItemCreate, db: Session = Depends(get_db)):
    """
    Lie un produit du stock (`inventory_items`) à un fournisseur avec un prix spécifique.
    """
    supplier = db.query(Supplier).filter(Supplier.id == item.supplier_id).first()
    inventory_item = db.query(InventoryItem).filter(InventoryItem.id == item.inventory_item_id).first()

    if not supplier:
        raise HTTPException(status_code=404, detail="Fournisseur introuvable")
    if not inventory_item:
        raise HTTPException(status_code=404, detail="Produit introuvable")

    existing = (
        db.query(SupplierItem)
        .filter_by(supplier_id=item.supplier_id, inventory_item_id=item.inventory_item_id)
        .first()
    )
    if existing:
        raise HTTPException(status_code=400, detail="Lien fournisseur-produit déjà existant")

    try:
        new_link = SupplierItem(**item.dict())
        db.add(new_link)
        db.commit()
        db.refresh(new_link)
        return new_link
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Erreur SQL (link_supplier_item): {str(e)}")


@router.get("/{supplier_id}/items", response_model=List[SupplierItemOut], summary="Lister les produits d’un fournisseur")
def get_supplier_items(supplier_id: int, db: Session = Depends(get_db)):
    """
    Retourne les produits liés à un fournisseur spécifique.
    """
    supplier = db.query(Supplier).filter(Supplier.id == supplier_id).first()
    if not supplier:
        raise HTTPException(status_code=404, detail="Fournisseur introuvable")

    try:
        return (
            db.query(SupplierItem)
            .filter(SupplierItem.supplier_id == supplier_id)
            .order_by(SupplierItem.id.asc())
            .all()
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur SQL (get_supplier_items): {str(e)}")
