from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from backend.db import get_db
from backend.models.menu_item import MenuItem

router = APIRouter(prefix="/api/public/menu", tags=["Menu"])

@router.get("/")
def list_menu_items(db: Session = Depends(get_db)):
    items = db.query(MenuItem).filter(MenuItem.is_active == True).all()
    if not items:
        raise HTTPException(status_code=404, detail="Aucun menu disponible.")
    return items
