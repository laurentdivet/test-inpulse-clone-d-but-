from pydantic import BaseModel
from typing import Optional

class CustomerOrderItemBase(BaseModel):
    menu_item_id: int
    quantity: int

class CustomerOrderItemCreate(CustomerOrderItemBase):
    pass

class CustomerOrderItemRead(CustomerOrderItemBase):
    id: int
    price: Optional[float] = None
    subtotal: Optional[float] = None

    class Config:
        orm_mode = True
