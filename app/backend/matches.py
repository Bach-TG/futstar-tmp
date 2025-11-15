from datetime import datetime, timezone
from typing import Literal
from uuid import UUID

from beanie.operators import And

from clients import Clients
from configs import get_logger
from hooks.error import ResourceNotFound
from schemas.matches import MatchEvents, MatchMetadata, MatchStats
from schemas.mongo.collections import MatchMetadataDB

logger = get_logger(__name__)
mongo_client = Clients.get_mongo_client()



class MatchOperations:
    @staticmethod
    async def get_match_metadata(match_id: str) -> MatchMetadata:
        match = await MatchMetadataDB.find_one(
            MatchMetadataDB.id == UUID(match_id)
        )
        if not match:
            logger.error(f"Match with ID {match_id} not found.")
            raise ResourceNotFound(f"Match with ID {match_id} not found.")
        match_metadata = MatchMetadata(
            status=match.status,
            match_id=str(match.id),
            home_team=match.home_team,
            away_team=match.away_team,
            competition=match.competition,
            home_team_logo=match.home_team_logo,
            away_team_logo=match.away_team_logo,
            match_date=match.match_time.isoformat() if match.match_time else None,
            home_team_score=None,
            away_team_score=None,
            time_in_match=None,
        )
        # if match.status == "Live" or match.status == "Ended":
        return match_metadata

    @staticmethod
    async def get_match(status: Literal["Scheduled", "Live", "Ended"] | None = None) -> list[MatchMetadata]:
        if status:
            matches_cursor = MatchMetadataDB.find(
                MatchMetadataDB.status == status
            )
        else:
            matches_cursor = MatchMetadataDB.find()
        matches: list[MatchMetadata] = []
        async for match in matches_cursor:
            match_metadata = MatchMetadata(
                status=match.status,
                match_id=str(match.id),
                home_team=match.home_team,
                away_team=match.away_team,
                competition=match.competition,
                home_team_logo=match.home_team_logo,
                away_team_logo=match.away_team_logo,
                match_date=match.match_time.isoformat() if match.match_time else None,
                home_team_score=None,
                away_team_score=None,
                time_in_match=None,
            )
            matches.append(match_metadata)
        return matches
            

    # @staticmethod
    # async def check_upcoming_matches(within_minutes: int = 5):
    #     now = datetime.now(timezone.utc)
    #     upcoming_time = now + timedelta(minutes=within_minutes)
    #     matches_cursor = MatchMetadataDB.find(
    #         And(
    #             MatchMetadataDB.match_time >= now,
    #             MatchMetadataDB.match_time <= upcoming_time,
    #             MatchMetadataDB.status == "Scheduled"
    #         )
    #     ).to_list()
    #     upcoming_matches: list[MatchMetadata] = []
    #     async for match in matches_cursor:
    #         match_metadata = MatchMetadata(
    #             status=match.status,
    #             match_id=str(match.id),
    #             home_team=match.home_team,
    #             away_team=match.away_team,
    #             competition=match.competition,
    #             home_team_logo=match.home_team_logo,
    #             away_team_logo=match.away_team_logo,
    #             match_date=match.match_time.isoformat(),
    #             home_team_score=None,
    #             away_team_score=None,
    #             time_in_match=None,
    #         )
    #         upcoming_matches.append(match_metadata)
    #     return upcoming_matches