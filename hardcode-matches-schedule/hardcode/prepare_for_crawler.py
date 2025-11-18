from clients import Clients
from configs import get_logger
from schemas.mongo.match_data_collection import MatchDataCollection

logger = get_logger(__name__)


async def prepare_for_crawler():

    data = {
        "match_id": "ce0a484a-a713-4ba6-b872-a503cdbb8ce8",
        "opta_url": "https://dataviz.theanalyst.com/opta-football-match-centre/?competitionId=4oogyu6o156iphvdvphwpck10&seasonId=2mr0u0l78k2gdsm79q56tb2fo&matchId=559m5skeluuo83bn5qad6rggk#tab-team-stats"
    }
    match_id = data["match_id"]
    url = data["opta_url"]
    print(f"Preparing match ID: {match_id} with URL: {url}")
    mongo_match_client = Clients.get_mongo_client(db_name=match_id)
    await mongo_match_client.initialize()
    match_data = MatchDataCollection(
        match_id=match_id,
        url=url,
    )

    try:
        await match_data.insert()
        logger.info(f"Inserted match data for match ID: {match_id}")
    except Exception as e:
        logger.error(f"Error inserting match data for match ID {match_id}: {e}")


if __name__ == "__main__":
    import asyncio

    asyncio.run(prepare_for_crawler())