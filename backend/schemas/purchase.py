from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class PurchaseBase(BaseModel):
supplier_id: int
amount: float


class PurchaseCreate(PurchaseBase):
pass


class PurchaseOut(PurchaseBase):
id: int
purchased_at: datetime
class Config:
from_attributes = True