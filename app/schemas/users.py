from datetime import datetime
from typing import Literal

from pydantic import BaseModel


class UserBalance(BaseModel):
    user_id: str
    balance: float
    wallet_address: str | None = None
    telegram_handle: str | None = None




