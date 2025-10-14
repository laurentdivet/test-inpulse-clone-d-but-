from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
from .customer_order_item import CustomerOrderItemCreate, CustomerOrderItemRead

class CustomerOrderBase(BaseModel):
    customer_id: int
    delivery_slot_id: Optional[int] = None
    status: Optional[str] = "pending"

class CustomerOrderCreate(CustomerOrderBase):
    items: List[CustomerOrderItemCreate]

class CustomerOrderRead(CustomerOrderBase):
    id: int
    created_at: datetime
    total_price: Optional[float] = None
    items: Optional[List[CustomerOrderItemRead]] = []

    class Config:
        orm_mode = True
