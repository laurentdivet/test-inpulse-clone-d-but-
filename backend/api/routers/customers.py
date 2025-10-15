from fastapi import APIRouter
from sqlalchemy import text
from backend.db import SessionLocal

router = APIRouter(prefix="/api/v1/customers", tags=["customers"])

@router.get("/{customer_id}/orders")
def get_orders(customer_id: int):
    with SessionLocal() as db:
        rows = db.execute(text("""
          SELECT o.id, o.created_at, SUM(oi.quantity) as total_items
          FROM orders o
          JOIN order_items oi ON oi.order_id=o.id
          WHERE o.customer_id=:cid
          GROUP BY o.id, o.created_at
          ORDER BY o.created_at DESC
        """), {"cid": customer_id}).mappings().all()
        return [dict(r) for r in rows]
