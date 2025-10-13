from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.db import get_db
from backend.models import Customer, MenuItem, CustomerOrder, CustomerOrderItem

router = APIRouter(prefix="/orders", tags=["orders"])

@router.post("/", summary="Créer une commande client")
def create_order(payload: dict, db: Session = Depends(get_db)):
    customer_id = payload.get("customer_id")
    items = payload.get("items", [])
    slot_id = payload.get("delivery_slot_id")

    if not customer_id or not items:
        raise HTTPException(status_code=400, detail="Requête incomplète.")

    customer = db.query(Customer).get(customer_id)
    if not customer:
        raise HTTPException(status_code=404, detail="Client introuvable.")

    order = CustomerOrder(customer_id=customer.id, delivery_slot_id=slot_id, status="pending")
    db.add(order)
    db.flush()

    total = 0.0
    for i in items:
        menu_item = db.query(MenuItem).get(i["menu_item_id"])
        if not menu_item:
            continue
        qty = i.get("quantity", 1)
        total_price = (menu_item.selling_price or 0) * qty
        db.add(CustomerOrderItem(order_id=order.id, menu_item_id=menu_item.id, quantity=qty, total_price=total_price))
        total += total_price

    order.total_amount = round(total, 2)
    db.commit()
    db.refresh(order)
    return {"order_id": order.id, "total": order.total_amount, "status": order.status}

@router.get("/{order_id}", summary="Consulter une commande")
def get_order(order_id: int, db: Session = Depends(get_db)):
    order = db.query(CustomerOrder).get(order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Commande introuvable.")
    return {
        "id": order.id,
        "customer_id": order.customer_id,
        "total_amount": order.total_amount,
        "status": order.status,
        "created_at": order.created_at.isoformat(),
        "items": [
            {
                "menu_item_id": i.menu_item_id,
                "quantity": i.quantity,
                "total_price": i.total_price,
            }
            for i in order.items
        ],
    }
