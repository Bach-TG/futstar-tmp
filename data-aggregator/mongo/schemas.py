from datetime import datetime, timezone
from uuid import UUID

from beanie import Document, Link
from pydantic import BaseModel, Field


class League(BaseModel):
    id: str = Field(..., description="ID of the league in Transfermarkt")
    name: str = Field(..., description="Name of the league")
    countryName: str = Field(..., description="Country name of the league")


class ClubsMetadata(Document):
    id: UUID
    club_id: str = Field(..., description="ID of the club in Transfermarkt")
    name: str = Field(..., description="Name of the club")
    league: League = Field(..., description="League information of the club")
    updated_at: datetime = Field(
        description="Timestamp of the last update to this record",
    )

    class Settings:
        name = "clubs_metadata"
        validate_on_save = True



class PlayersMetadata(Document):
    id: UUID
    player_id: str = Field(..., description="ID of the player in Transfermarkt")
    name: str = Field(..., description="Name of the player")
    age: int | None = Field(..., description="Age of the player")
    height: int | None = Field(..., description="Height of the player")
    nationality: str | None = Field(..., description="Nationality of the player")
    position: str | None = Field(..., description="Position information of the player")
    foot: str | None = Field(..., description="Preferred foot of the player")
    club: Link[ClubsMetadata] = Field(..., description="Reference to the player's club")
    club_id: str = Field(..., description="ID of the club in Transfermarkt")
    updated_at: datetime = Field(
        description="Timestamp of the last update to this record",
    )

    class Settings:
        name = "players_metadata"
        validate_on_save = True



class MatchesMetadata(Document):
    id: UUID
    match_id: str = Field(..., description="ID of the match in Transfermarkt")
    date: datetime = Field(..., description="Date and time of the match")
    status: str = Field(..., description="Status of the match")
    home_team: Link[ClubsMetadata] = Field(
        ..., description="Reference to the home team"
    )
    away_team: Link[ClubsMetadata] = Field(
        ..., description="Reference to the away team"
    )
    home_score: int | None = Field(..., description="Score of the home team")
    away_score: int | None = Field(..., description="Score of the away team")
    competition: str = Field(..., description="Competition information of the match")
    updated_at: datetime = Field(
        description="Timestamp of the last update to this record",
    )

    class Settings:
        name = "matches_metadata"
        validate_on_save = True


DocumentModels = [ClubsMetadata, PlayersMetadata, MatchesMetadata]
