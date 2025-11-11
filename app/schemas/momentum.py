from pydantic import BaseModel


class MomentumIndex(BaseModel):
    time_in_match: str  # e.g., "45:00"
    momentum_value: float  # e.g., 0.75 representing 75% momentum