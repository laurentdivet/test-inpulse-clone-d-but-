from __future__ import annotations
from contextlib import contextmanager
from sqlalchemy import select, update, text
from sqlalchemy.orm import Session
from backend.db import SessionLocal
from backend.models import InventoryItem, StockMovement, InventoryAuditLog
from datetime import datetime

@contextmanager
def db_session():
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()

def _lock_inventory_item(db: Session, item_id: int) -> InventoryItem:
    # verrou pessimiste pour éviter survente
    row = db.execute(text("SELECT * FROM inventory_items WHERE id=:id FOR UPDATE"), {"id": item_id}).mappings().first()
    if not row:
        raise ValueError("InventoryItem introuvable")
    return db.get(InventoryItem, item_id)

def adjust_inventory(item_id: int, new_qty: float, user_id: int | None = None, note: str | None = None):
    with db_session() as db:
        item = _lock_inventory_item(db, item_id)
        old = item.current_qty
        diff = new_qty - old

        item.current_qty = new_qty
        item.last_inventory_at = datetime.utcnow()
        db.add(InventoryAuditLog(inventory_item_id=item.id, old_qty=old, new_qty=new_qty, difference=diff, user_id=user_id, note=note))
        db.add(StockMovement(inventory_item_id=item.id, movement_type="ADJUST", quantity=diff, source="inventory", user_id=user_id))

def reserve_stock(item_id: int, qty: float, user_id: int | None = None):
    with db_session() as db:
        item = _lock_inventory_item(db, item_id)
        if item.current_qty < qty:
            raise ValueError("Stock insuffisant")
        # on ne touche pas current_qty ici : on trace la RESERVE pour calcul available = current - reserved
        db.add(StockMovement(inventory_item_id=item.id, movement_type="RESERVE", quantity=qty, source="cart", user_id=user_id))

def release_stock(item_id: int, qty: float, user_id: int | None = None):
    with db_session() as db:
        _ = _lock_inventory_item(db, item_id)
        db.add(StockMovement(inventory_item_id=item_id, movement_type="RELEASE", quantity=qty, source="cart", user_id=user_id))

def commit_stock(item_id: int, qty: float, user_id: int | None = None):
    with db_session() as db:
        item = _lock_inventory_item(db, item_id)
        if item.current_qty < qty:
            raise ValueError("Stock insuffisant au commit")
        item.current_qty -= qty
        db.add(StockMovement(inventory_item_id=item.id, movement_type="OUT", quantity=qty, source="order", user_id=user_id))

def get_available_qty(db: Session, item_id: int) -> float:
    # available = current - (RESERVE - RELEASE en cours)
    current = db.get(InventoryItem, item_id).current_qty
    reserves = db.execute(text("""
      SELECT COALESCE(SUM(CASE WHEN movement_type='RESERVE' THEN quantity
                               WHEN movement_type='RELEASE' THEN -quantity ELSE 0 END),0) as reserved
      FROM stock_movements WHERE inventory_item_id=:iid
    """), {"iid": item_id}).scalar() or 0.0
    return current - max(reserves, 0.0)
