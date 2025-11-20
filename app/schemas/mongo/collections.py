from datetime import datetime, timezone
from typing import Literal
from uuid import UUID, uuid4

from beanie import Document, Link
from pydantic import BaseModel, Field


class MatchMetadataDB(Document):
    id: UUID = Field(default_factory=uuid4, description="Unique identifier for the match")
    status: Literal["Scheduled", "Live", "Ended"] = Field(default="Scheduled", description="Status of the match (Scheduled, Live, Ended)")
    # match_id: int = Field(default=..., description="Unique match identifier from the data source")
    home_team: str = Field(default=..., description="Name of the home team")
    away_team: str = Field(default=..., description="Name of the away team")
    match_time: datetime | None = None
    competition: str = Field(default=..., description="Name of the competition or league")
    home_team_logo: str = Field(default=..., description="URL to the home team logo")
    away_team_logo: str = Field(default=..., description="URL to the away team logo")
    opta_url: str | None = Field(default=None, description="URL to the Opta data for the match")
    mongodb_name: str | None = Field(default=None, description="Name of the MongoDB database")

    class Settings:
        name = "match_metadata"  # Collection name in MongoDB
        validate_on_save = True



class UserMetadataDB(Document):
    id: UUID = Field(default_factory=uuid4, description="Unique identifier for the user match metadata")
    wallet_address: str | None = Field(default=None, description="User's wallet address")
    balance: float | None = Field(default=None, description="User's balance in the application")
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), description="Timestamp of the metadata record")
    bonus_points: float | None = Field(default=0, description="Bonus points awarded to the user")
    telegram_handle: str | None = Field(default=None, description="User's Telegram handle")

    class Settings:
        name = "user_metadata"  # Collection name in MongoDB
        validate_on_save = True
        indexes = ["wallet_address"]




class PositionHistoryDB(Document):
    id: UUID = Field(default_factory=uuid4, description="Unique identifier for the transaction history")
    type: Literal["Long", "Short"] = Field(default=..., description="Type of the transaction (Long or Short)")
    amount: float = Field(default=..., description="Amount of the transaction")
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), description="Timestamp of the transaction")
    duration: Literal["30s", "1m", "2m", "3m", "5m", "10m"] = Field(default=..., description="Duration of the transaction")
    entry_value: float = Field(default=..., description="Entry price for the transaction")
    pnl: float = Field(default=..., description="Profit and Loss for the transaction")
    user_id: str = Field(default=..., description="Unique identifier for the user")
    match_id: str = Field(default=..., description="Unique identifier for the match")
    status: Literal["Open", "Closed"] = Field(default="Open", description="Status of the position (Open or Closed)")
    time_in_match_entry: str = Field(default=..., description="Time in match when the position was entered")
    bonus_points_rewarded: float | None = Field(default=0, description="Bonus points rewarded for this position")
    class Settings:
        name = "position_history"  # Collection name in MongoDB
        validate_on_save = True
        indexes = ["id"]


# class MatchStatsDB(Document):
#     id: UUID = Field(default_factory=uuid4, description="Unique identifier for the match statistics")
#     match: Link[MatchMetadataDB] = Field(default=..., description="Reference to the associated match metadata")
#     stats_data: dict = Field(default=..., description="Dictionary containing various match statistics")

#     class Settings:
#         name = "match_stats"  # Collection name in MongoDB
#         validate_on_save = True



DocumentModels = [MatchMetadataDB, UserMetadataDB, PositionHistoryDB]
    






