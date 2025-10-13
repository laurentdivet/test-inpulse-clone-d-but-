from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.db import get_db
from backend.models.customer_order import CustomerOrder
from backend.models.customer_order_item import CustomerOrderItem
from backend.models.menu_item import MenuItem

router = APIRouter(prefix="/api/public/orders", tags=["Orders"])

@router.post("/")
def create_order(customer_id: int, delivery_slot_id: int, items: list[dict], db: Session = Depends(get_db)):
    """
    items = [{"menu_item_id": 1, "quantity": 2}, {"menu_item_id": 5, "quantity": 1}]
    """
    order_total = 0
    order_items = []

    for item in items:
        menu_item = db.query(MenuItem).filter(MenuItem.id == item["menu_item_id"]).first()
        if not menu_item:
            raise HTTPException(status_code=404, detail=f"Menu item {item['menu_item_id']} introuvable")
        subtotal = menu_item.selling_price * item["quantity"]
        order_total += subtotal
        order_items.append(CustomerOrderItem(menu_item_id=menu_item.id, quantity=item["quantity"],
                                             unit_price=menu_item.selling_price, subtotal=subtotal))

    order = CustomerOrder(customer_id=customer_id, delivery_slot_id=delivery_slot_id, total_amount=order_total)
    db.add(order)
    db.flush()
    for item in order_items:
        item.order_id = order.id
        db.add(item)
    db.commit()
    db.refresh(order)
    return {"message": "Commande créée avec succès", "order_id": order.id, "total": order_total}
