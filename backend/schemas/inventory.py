from pydantic import BaseModel
from typing import Optional


class InventoryBase(BaseModel):
sku: str
name: str
quantity: float = 0
unit: str = "unit"
min_threshold: float = 0


class InventoryCreate(InventoryBase):
pass


class InventoryUpdate(BaseModel):
name: Optional[str] = None
quantity: Optional[float] = None
unit: Optional[str] = None
min_threshold: Optional[float] = None


class InventoryOut(InventoryBase):
id: int
class Config:
from_attributes = True