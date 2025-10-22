from datetime import datetime, timezone

from pydantic import BaseModel

from clients import Clients
from configs import get_logger
from hooks.error import FailedExternalAPI, GenericServiceError
from utils import hasher
from utils.endpoints import TransfermarktAPI
from utils.enums import SupportedCompetition

logger = get_logger("competition-aggregator")

http_client = Clients.get_http_client().get_http_client()


class ClubInfo(BaseModel):
    id: str
    name: str


async def get_current_season() -> str:
    current_year = datetime.now(timezone.utc).year
    year_two_digits = str(current_year)[-2:]
    if datetime.now(timezone.utc).month >= 7:
        return f"{year_two_digits}-{str(current_year + 1)[-2:]}"
    else :
        return f"{str(current_year - 1)[-2:]}-{year_two_digits}"

class CompetitionDataAggregator:
    @staticmethod
    async def get_competition_id(competition: str) -> str:
        url = TransfermarktAPI.Competition.search(competition_name=competition)
        try:
            response = await http_client.get_response_async(url=url)
            return response["results"][0]["id"] # pyright: ignore[reportCallIssue, reportArgumentType, reportUnknownVariableType]
        except (GenericServiceError, FailedExternalAPI) as e:
            raise FailedExternalAPI(
                f"Failed to fetch competition ID for {competition}: {str(e)}"
            ) from e
        except Exception as e:
            raise Exception(
                f"An unexpected error occurred while fetching competition ID for {competition}: {str(e)}"
            ) from e

    @staticmethod
    async def get_competition_clubs(competition_id: str) -> list[ClubInfo]:
        url = TransfermarktAPI.Competition.get_clubs(competition_id=competition_id)

        params = {
            "season_id": await get_current_season()
        }
        max_tries = 10
        while max_tries > 0:
            try:
                response = await http_client.get_response_async(url=url, params=params)
                return [ClubInfo.model_validate(club) for club in response["clubs"]]
            except (GenericServiceError, FailedExternalAPI) as e:
                raise FailedExternalAPI(
                    f"Failed to fetch clubs for competition ID {competition_id}: {str(e)}"
                ) from e
            except Exception as e:
                raise Exception(
                    f"An unexpected error occurred while fetching clubs for competition ID {competition_id}: {str(e)}"
                ) from e
            finally:
                max_tries -= 1
            