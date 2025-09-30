from fastapi import FastAPI
from sqlalchemy import text
from database import engine

app = FastAPI()

@app.get("/")
def home():
    return {"message": "Bienvenue sur ton API 🚀"}

@app.get("/orders")
def get_orders(limit: int = 5):
    """
    Retourne un extrait des commandes TastyIgniter (table ti_orders)
    """
    with engine.connect() as conn:
        result = conn.execute(text("""
            SELECT order_id, customer_id, order_type, order_total, created_at
            FROM ti_orders
            LIMIT :limit;
        """), {"limit": limit})
        rows = [dict(row._mapping) for row in result]
    return {"orders": rows}

