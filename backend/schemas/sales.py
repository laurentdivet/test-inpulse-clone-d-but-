from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class OrderItemIn(BaseModel):
menu_item: str
quantity: int = 1
line_total: float


class OrderCreate(BaseModel):
source_system: str = "POS"
customer_id: Optional[int] = None
items: List[OrderItemIn]


class OrderOut(BaseModel):
id: int
total: float
order_date: datetime
class Config:
from_attributes = True


class SalesKPI(BaseModel):
orders_count: int
revenue: float