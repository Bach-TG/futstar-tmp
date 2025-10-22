from datetime import datetime, timezone

from clients import Clients
from configs import get_logger
from hooks.error import FailedExternalAPI, GenericServiceError, ResourceNotFound
from mongo.schemas import ClubsMetadata, PlayersMetadata
from utils import hasher
from utils.endpoints import TransfermarktAPI
from utils.enums import SupportedCompetition

from .clubs import ClubsDataAggregator, PlayerInfo

logger = get_logger("players-aggregator")

mongo_client = Clients.get_mongo_client()
http_client = Clients.get_http_client().get_http_client()


class PlayersDataAggregator:
    @staticmethod
    async def save_player_metadata(player: PlayerInfo):
        url = TransfermarktAPI.Player.profile(player_id=player.id)
        try:
            player_profile = await http_client.get_response_async(url=url)
            update_time=datetime.now(timezone.utc)
            club = await ClubsMetadata.find(ClubsMetadata.club_id == player.club_id).sort(-ClubsMetadata.updated_at).first_or_none()
            if not club:
                raise ResourceNotFound(f"Club with ID {player.club_id} not found for player ID {player.id}")
            player_metadata = PlayersMetadata(
                id=hasher.get_hash(f"{player.id}-players-metadata-{update_time.isoformat()}"),
                player_id=player_profile["id"],                           
                name=player_profile["name"],                               
                age=player.age if player.age else None,
                club=club,
                foot=player_profile["foot"] if player_profile.get("foot") else None,
                position=player.posititon if player.posititon else None,
                nationality=player.nationality if player.nationality else None,
                updated_at=update_time,
                height=player.height if player.height else None,
                club_id=player.club_id,
            )
            await player_metadata.save()

        except (GenericServiceError, FailedExternalAPI) as e:
            raise FailedExternalAPI(
                f"Failed to fetch player metadata for player ID {player.id}: {str(e)}"
            ) from e
        except Exception as e:
            raise Exception(
                f"An unexpected error occurred while fetching player metadata for player ID {player.id}: {str(e)}"
            ) from e

    

