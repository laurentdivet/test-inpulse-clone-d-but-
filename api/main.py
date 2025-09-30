from fastapi import FastAPI
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String, Float, TIMESTAMP, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

app = FastAPI()

# 🔗 Connexion MySQL (adapter le mot de passe si besoin)
DATABASE_URL = "mysql+mysqlconnector://root@127.0.0.1/inpulse_api"

engine = create_engine(DATABASE_URL, echo=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# 🎯 Modèle Order (SQLAlchemy)
class OrderDB(Base):
    __tablename__ = "orders"

    order_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    customer = Column(String(255), nullable=False)
    total = Column(Float, nullable=False)
    created_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))

# Création de la table si elle n’existe pas
Base.metadata.create_all(bind=engine)

# 🎯 Schéma Pydantic (entrée API)
class Order(BaseModel):
    customer: str
    total: float

@app.get("/ping")
def ping():
    return {"message": "pong"}

@app.post("/orders/")
def create_order(order: Order):
    db = SessionLocal()
    db_order = OrderDB(customer=order.customer, total=order.total)
    db.add(db_order)
    db.commit()
    db.refresh(db_order)
    db.close()

    return {
        "message": "Order saved",
        "order": {
            "order_id": db_order.order_id,
            "customer": db_order.customer,
            "total": db_order.total,
            "created_at": db_order.created_at
        }
    }

@app.get("/orders/")
def list_orders():
    db = SessionLocal()
    orders = db.query(OrderDB).all()
    db.close()
    return orders
