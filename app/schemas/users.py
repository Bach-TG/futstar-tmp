from datetime import datetime
from typing import Literal

from pydantic import BaseModel


class UserBalance(BaseModel):
    user_id: str
    balance: float


class MomentumPositions(BaseModel):
    type: Literal['Long', 'Short']
    duration: int  # in seconds
    entry_price: float
    pnl: float

