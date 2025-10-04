from pydantic import BaseModel
from typing import Optional, List
from datetime import date, datetime


class ForecastOut(BaseModel):
id: int
date: date
menu_item: str
horizon: int
yhat: float
yhat_lower: Optional[float] = None
yhat_upper: Optional[float] = None
class Config:
from_attributes = True


class ForecastQuery(BaseModel):
start: Optional[date] = None
end: Optional[date] = None
menu_item: Optional[str] = None
horizon: Optional[int] = None