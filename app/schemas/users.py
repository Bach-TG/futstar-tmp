from datetime import datetime
from typing import Literal

from pydantic import BaseModel


class UserMetadata(BaseModel):
    user_id: str
    balance: float | None = None
    wallet_address: str | None = None
    telegram_handle: str | None = None
    bonus_points: float | None = 0




