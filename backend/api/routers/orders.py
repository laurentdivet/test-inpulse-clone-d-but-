from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from backend.services.order_service import checkout_order

router = APIRouter(prefix="/api/v1/orders", tags=["orders"])

class OrderItem(BaseModel):
    menu_item_id: int
    qty: float

class CheckoutBody(BaseModel):
    store_id: int
    items: list[OrderItem]
    customer_id: int | None = None
    user_id: int | None = None

@router.post("/checkout")
def post_checkout(b: CheckoutBody):
    try:
        checkout_order(b.store_id, [i.model_dump() for i in b.items], b.customer_id, b.user_id)
        return {"status": "ok"}
    except Exception as e:
        raise HTTPException(400, detail=str(e))
