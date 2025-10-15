from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from backend.services.inventory_service import adjust_inventory
router = APIRouter(prefix="/api/v1/inventory", tags=["inventory"])

class AdjustPayload(BaseModel):
    item_id: int
    new_qty: float
    user_id: int | None = None
    note: str | None = None

@router.post("/adjust")
def post_adjust(payload: AdjustPayload):
    try:
        adjust_inventory(payload.item_id, payload.new_qty, payload.user_id, payload.note)
        return {"status": "ok"}
    except Exception as e:
        raise HTTPException(400, detail=str(e))
