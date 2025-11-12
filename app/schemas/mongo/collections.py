from datetime import datetime, timezone
from typing import Literal
from uuid import UUID, uuid4

from beanie import Document
from pydantic import BaseModel, Field


class MatchMetadata(Document):
    id: UUID = Field(default_factory=uuid4, description="Unique identifier for the match")
    status: Literal["Scheduled", "Live", "Ended"] = Field(default="Scheduled", description="Status of the match (Scheduled, Live, Ended)")
    home_team: str = Field(default=..., description="Name of the home team")
    away_team: str = Field(default=..., description="Name of the away team")
    match_time: datetime = Field(default=..., description="Date and time of the match")
    competition: str = Field(default=..., description="Name of the competition or league")
    home_team_logo: str = Field(default=..., description="URL to the home team logo")
    away_team_logo: str = Field(default=..., description="URL to the away team logo")
    opta_url: str | None = Field(default=None, description="URL to the Opta data for the match")
    mongodb_name: str | None = Field(default=None, description="Name of the MongoDB database")

    class Settings:
        name = "match_metadata"  # Collection name in MongoDB
        validate_on_save = True



class UserMetadata(Document):
    id: UUID = Field(default_factory=uuid4, description="Unique identifier for the user match metadata")
    wallet_address: str = Field(default=..., description="User's wallet address")
    balance: float = Field(default=..., description="User's balance in the application")
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), description="Timestamp of the metadata record")

    class Settings:
        name = "user_metadata"  # Collection name in MongoDB
        validate_on_save = True




class PositionHistory(Document):
    id: UUID = Field(default_factory=uuid4, description="Unique identifier for the transaction history")
    type: Literal["Long", "Short"] = Field(default=..., description="Type of the transaction (Long or Short)")
    amount: float = Field(default=..., description="Amount of the transaction")
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), description="Timestamp of the transaction")
    duration: int = Field(default=..., description="Duration of the transaction in seconds")
    entry_price: float = Field(default=..., description="Entry price for the transaction")
    pnl: float = Field(default=..., description="Profit and Loss for the transaction")

    class Settings:
        name = "position_history"  # Collection name in MongoDB
        validate_on_save = True


class Ma
    






