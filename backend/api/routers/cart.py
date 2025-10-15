from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from backend.services.inventory_service import reserve_stock, release_stock
router = APIRouter(prefix="/api/v1/cart", tags=["cart"])

class ReservePayload(BaseModel):
    item_id: int
    qty: float
    user_id: int | None = None

@router.post("/reserve")
def post_reserve(p: ReservePayload):
    try:
        reserve_stock(p.item_id, p.qty, p.user_id)
        return {"status": "ok"}
    except Exception as e:
        raise HTTPException(400, detail=str(e))

@router.post("/release")
def post_release(p: ReservePayload):
    try:
        release_stock(p.item_id, p.qty, p.user_id)
        return {"status": "ok"}
    except Exception as e:
        raise HTTPException(400, detail=str(e))
