import json

from pydantic import BaseModel

from clients import Clients
from configs import get_logger
from schemas.mongo.futstar_collections import MatchMetadataDB

logger = get_logger(__name__)
mongo_client = Clients.get_mongo_client()

class MatchCrawledData(BaseModel):
    match_id: str
    opta_url: str | None




async def get_all_scheduled_matches():
    """Fetch all scheduled matches from the database.

    Returns:
        list[MatchMetadataDB]: A list of all scheduled matches.
    """
    await mongo_client.initialize()
    matches = await MatchMetadataDB.find_all().to_list()
    scheduled_matches = [match for match in matches if match.status != "Ended"]
    logger.info(f"Fetched {len(scheduled_matches)} scheduled matches from the database.")
    printed_data = [MatchCrawledData(match_id=str(match.id), opta_url=match.opta_url) for match in scheduled_matches]

    with open("scheduled_matches.json", "w") as f:
        json.dump([data.model_dump() for data in printed_data], f, indent=4)


if __name__ == "__main__":
    import asyncio

    asyncio.run(get_all_scheduled_matches())


