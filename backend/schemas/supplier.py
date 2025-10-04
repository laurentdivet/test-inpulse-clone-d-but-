from pydantic import BaseModel, EmailStr
from typing import Optional


class SupplierBase(BaseModel):
name: str
email: Optional[EmailStr] = None
phone: Optional[str] = None


class SupplierCreate(SupplierBase):
pass


class SupplierUpdate(BaseModel):
email: Optional[EmailStr] = None
phone: Optional[str] = None


class SupplierOut(SupplierBase):
id: int
class Config:
from_attributes = True