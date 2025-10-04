from pydantic import BaseModel
from typing import Optional


class Msg(BaseModel):
message: str


class Page(BaseModel):
page: int = 1
size: int = 50


class PageInfo(BaseModel):
total: int
page: int
size: int