#!/usr/bin/env python3
import os
from sqlalchemy import text
from backend.db import SessionLocal

def run_reorder_suggestions():
    with SessionLocal() as db:
        rows = db.execute(text("""
          SELECT id, store_id, supplier_id, current_qty, min_qty, target_qty
          FROM inventory_items
          WHERE item_type='ingredient' AND supplier_id IS NOT NULL
        """)).mappings().all()

        suggestions = []
        for r in rows:
            if r["current_qty"] < r["min_qty"]:
                to_order = max(r["target_qty"] - r["current_qty"], 0)
                if to_order > 0:
                    suggestions.append({
                        "inventory_item_id": r["id"],
                        "supplier_id": r["supplier_id"],
                        "store_id": r["store_id"],
                        "qty": to_order
                    })
        return suggestions

if __name__ == "__main__":
    sugs = run_reorder_suggestions()
    print({"suggestions": sugs})
