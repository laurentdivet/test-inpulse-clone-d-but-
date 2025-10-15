from __future__ import annotations
from sqlalchemy.orm import Session
from sqlalchemy import select, text
from backend.db import SessionLocal
from backend.models import MenuItem, InventoryItem, Sale
from .inventory_service import reserve_stock, release_stock, commit_stock, db_session
from datetime import datetime, date

def find_inventory_item_for_menu(store_id: int, menu_item_id: int) -> InventoryItem | None:
    with db_session() as db:
        return db.execute(
            select(InventoryItem).where(
                InventoryItem.store_id==store_id,
                InventoryItem.item_type=="menu",
                InventoryItem.menu_item_id==menu_item_id
            )
        ).scalar_one_or_none()

def checkout_order(store_id: int, items: list[dict], customer_id: int | None = None, user_id: int | None = None):
    """
    items: [{menu_item_id: int, qty: float}]
    1) commit stock OUT
    2) enregistre ventes (table sales) par menu/store/date
    """
    today = date.today()
    with db_session() as db:
        for it in items:
            menu_id = it["menu_item_id"]
            qty = float(it["qty"])
            inv = db.execute(
                select(InventoryItem).where(
                    InventoryItem.store_id==store_id,
                    InventoryItem.item_type=="menu",
                    InventoryItem.menu_item_id==menu_id
                ).with_for_update()
            ).scalar_one_or_none()
            if not inv:
                raise ValueError(f"Aucun stock menu pour store={store_id}, menu_item_id={menu_id}")

            if inv.current_qty < qty:
                raise ValueError("Stock insuffisant")

            inv.current_qty -= qty
            db.execute(text("""
                INSERT INTO stock_movements(inventory_item_id,movement_type,quantity,source,user_id)
                VALUES (:iid,'OUT',:q,'order',:uid)
            """), {"iid": inv.id, "q": qty, "uid": user_id})

            # upsert vente (Sales) “inventaire => vente réelle”
            db.execute(text("""
                INSERT INTO sales (store_id, menu_item_id, sales_date, quantity)
                VALUES (:sid,:mid,:d,:q)
                ON DUPLICATE KEY UPDATE quantity = quantity + VALUES(quantity)
            """), {"sid": store_id, "mid": menu_id, "d": today, "q": qty})
