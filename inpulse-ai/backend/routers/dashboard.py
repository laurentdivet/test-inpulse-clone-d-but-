from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from jose import jwt, JWTError
from db import SessionLocal               # ✅ corrigé
from models import sales as msales
from core.settings import settings

router = APIRouter(prefix="/dashboard", tags=["dashboard"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def check_token(token: str):
    try:
        jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALG])
    except JWTError:
        raise HTTPException(401, "Invalid token")

@router.get("/kpi")
def dashboard_kpi(authorization: str = Header(...), db: Session = Depends(get_db)):
    token = authorization.replace("Bearer ", "")
    check_token(token)

    ca_total = db.query(func.sum(msales.SalesFact.total)).scalar() or 0
    marge_totale = db.query(func.sum(msales.SalesFact.gross_margin)).scalar() or 0

    top_ca = (
        db.query(msales.SalesFact.menu_item, func.sum(msales.SalesFact.total).label("ca"))
        .group_by(msales.SalesFact.menu_item)
        .order_by(func.sum(msales.SalesFact.total).desc())
        .limit(5)
        .all()
    )

    return {
        "ca_total": ca_total,
        "marge_totale": marge_totale,
        "top_ca": [{"menu_item": r[0], "ca": r[1]} for r in top_ca]
    }
