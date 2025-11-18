import json
from datetime import datetime

from pydantic import BaseModel

from clients import Clients
from configs import get_logger
from schemas.mongo.futstar_collections import MatchMetadataDB

logger = get_logger(__name__)
mongo_client = Clients.get_mongo_client()


async def add_a_scheduled_match():
    await mongo_client.initialize()
    match = MatchMetadataDB(
        home_team="Team A",
        away_team="Team B",
        match_time=datetime.fromisoformat("2024-12-31T15:00:00+00:00"),
        status="Scheduled",
        competition="Premier League",
        home_team_logo="https://example.com/logos/team_a.png",
        away_team_logo="https://example.com/logos/team_b.png",
        opta_url="https://example.com/opta/1234567890",
    )
    await match.insert()
    logger.info(f"Added scheduled match with ID: {match.match_id}")


if __name__ == "__main__":
    import asyncio

    asyncio.run(add_a_scheduled_match())