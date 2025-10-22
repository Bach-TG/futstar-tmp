from datetime import datetime, timezone

from pydantic import BaseModel

from clients import Clients
from configs import get_logger
from hooks.error import FailedExternalAPI, GenericServiceError
from mongo.schemas import ClubsMetadata, League
from utils import hasher
from utils.endpoints import TransfermarktAPI
from utils.enums import SupportedCompetition

from .competition import CompetitionDataAggregator, get_current_season

logger = get_logger("clubs-aggregator")

mongo_client = Clients.get_mongo_client()
http_client = Clients.get_http_client().get_http_client()


class PlayerInfo(BaseModel):
    id: str
    name: str
    nationality: str | None
    club_id: str
    posititon: str | None
    height: int | None
    age: int | None


class ClubsDataAggregator:
    @staticmethod
    async def save_club_metadata(club_id: str):
        url = TransfermarktAPI.Club.profile(club_id=club_id)
        try:
            update_time=datetime.now(timezone.utc)
            response = await http_client.get_response_async(url=url)
            club_metadata = ClubsMetadata(
                id=hasher.get_hash(f"{club_id}-clubs-metadata-{update_time.isoformat()}"),
                club_id=response["id"],                             # pyright: ignore[reportCallIssue, reportArgumentType, reportUnknownArgumentType]
                name=response["name"],                               # pyright: ignore[reportCallIssue, reportArgumentType, reportUnknownArgumentType]
                league=League.model_validate(response["league"]),   # pyright: ignore[reportCallIssue, reportArgumentType]
                updated_at=update_time,
            )
            await club_metadata.save()
        except (GenericServiceError, FailedExternalAPI) as e:
            logger.error(f"Failed to fetch club metadata for club ID {club_id}: {str(e)}")
            raise FailedExternalAPI(
                f"Failed to fetch club metadata for club ID {club_id}: {str(e)}"
            ) from e
        except Exception as e:
            logger.error(f"An unexpected error occurred while fetching club metadata for club ID {club_id}: {str(e)}")
            raise Exception(
                f"An unexpected error occurred while fetching club metadata for club ID {club_id}: {str(e)}"
            ) from e

    @staticmethod
    async def aggregate_clubs_for_competition(competition: SupportedCompetition):
        try:
            competition_id = await CompetitionDataAggregator.get_competition_id(
                competition=competition.value
            )
            clubs = await CompetitionDataAggregator.get_competition_clubs(
                competition_id=competition_id
            )
            for club in clubs:
                logger.info(f"Aggregating club metadata for club ID {club.id} - {club.name}")
                await ClubsDataAggregator.save_club_metadata(club_id=club.id)
                logger.info(f"Saved metadata for club ID {club.id} - {club.name}")
        except FailedExternalAPI as e:
            raise FailedExternalAPI(
                f"Failed to aggregate clubs for competition {competition.value}: {str(e)}"
            ) from e
        except Exception as e:
            raise Exception(
                f"An unexpected error occurred while aggregating clubs for competition {competition.value}: {str(e)}"
            ) from e

    @staticmethod
    async def get_club_players(club_id: str) -> list[PlayerInfo]:
        url = TransfermarktAPI.Club.players(club_id=club_id)
        params = {
            "season_id": await get_current_season()
        }
        try:
            response = await http_client.get_response_async(url=url, params=params)
            return [
                PlayerInfo(
                    id=player["id"],        
                    name=player["name"],   
                    nationality=player["nationality"][0] if player.get("nationality") else None,      
                    age=int(player["age"]) if player.get("age") else None,
                    club_id=club_id,
                    posititon=player["position"] if player.get("position") else None,
                    height=int(player["height"]) if player.get("height") else None,
                ) for player in response["players"]           
            ]
        except (GenericServiceError, FailedExternalAPI) as e:
            raise FailedExternalAPI(
                f"Failed to fetch players for club ID {club_id}: {str(e)}"
            ) from e
        except Exception as e:
            raise Exception(
                f"An unexpected error occurred while fetching players for club ID {club_id}: {str(e)}"
            ) from e
