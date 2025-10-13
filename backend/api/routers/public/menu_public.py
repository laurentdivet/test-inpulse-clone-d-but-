# -*- coding: utf-8 -*-
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.db import get_db
from backend.models import MenuItem

router = APIRouter(prefix="/menu", tags=["menu"])

@router.get("/", summary="Lister tous les plats disponibles")
def list_menu_items(db: Session = Depends(get_db)):
    items = db.query(MenuItem).all()
    return [i.as_dict() for i in items]
