from pydantic import BaseModel
from datetime import date, datetime

class ForecastVsActualOut(BaseModel):
    day: date
    store_id: int
    menu_item_id: int
    model_version: str
    forecast_qty: float
    actual_qty: float
    abs_error: float
    ape_percent: float
    last_update: datetime
