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
    image_url: str = Field(..., description="URL of the club's image")
    official_name: str = Field(..., description="Official name of the club")
    website: str = Field(..., description="Official website of the club")
    stadium: str = Field(..., description="Name of the club's stadium")
    league: League = Field(..., description="League information of the club")

    class Settings:
        name = "clubs_metadata"
        validate_on_save = True


class Position(BaseModel):
    main: str = Field(..., description="Main position of the player")
    other: list[str] = Field(..., description="Other positions of the player")


class PlayersMetadata(Document):
    id: UUID
    player_id: str = Field(..., description="ID of the player in Transfermarkt")
    name: str = Field(..., description="Name of the player")
    description: str = Field(..., description="Description of the player")
    url: str = Field(..., description="URL of the player's Transfermarkt page")
    image_url: str = Field(..., description="URL of the player's image")
    nationality: str = Field(..., description="Nationality of the player")
    position: Position = Field(..., description="Position information of the player")
    height: str = Field(..., description="Height of the player")
    foot: str = Field(..., description="Preferred foot of the player")

    class Settings:
        name = "players_metadata"
        validate_on_save = True


class PlayerClubHistory(Document):
    id: UUID
    player: Link[PlayersMetadata] = Field(..., description="Reference to the player")
    age: int = Field(..., description="Age of the player at that time")
    club: Link[ClubsMetadata] = Field(..., description="Reference to the club")
    shirt_number: str = Field(..., description="Shirt number of the player at the club")
    joined: str = Field(..., description="Date when the player joined the club")
    contractExpires: str = Field(
        ..., description="Date when the player's contract expires"
    )
    market_value: int = Field(
        ..., description="Market value of the player at that time"
    )
    last_updated: datetime = Field(
        description="Timestamp of the last update to this record",
    )

    class Settings:
        name = "player_club_history"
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
    competition: League = Field(..., description="Competition information of the match")
    last_updated: datetime = Field(
        description="Timestamp of the last update to this record",
    )

    class Settings:
        name = "matches_metadata"
        validate_on_save = True


DocumentModels = [ClubsMetadata, PlayersMetadata, PlayerClubHistory, MatchesMetadata]
