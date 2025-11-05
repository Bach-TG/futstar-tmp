from clients import Clients
from configs import get_logger
from hooks.error import FailedExternalAPI, ResourceNotFound
from utils.enums import SupportedCompetition

from .clubs import ClubsDataAggregator
from .competition import CompetitionDataAggregator
from .players import PlayersDataAggregator

logger = get_logger("raw-data-aggregator")

mongo_client = Clients.get_mongo_client()

async def aggregate_clubs_data():
    await mongo_client.initialize()
    for competition in SupportedCompetition:
        logger.info(f"Starting aggregation for competition: {competition.value}")
        try:
            await ClubsDataAggregator.aggregate_clubs_for_competition(competition=competition)
            logger.info(f"Completed aggregation for competition: {competition.value}")
        except FailedExternalAPI as e:
            logger.error(f"Failed to aggregate data for competition {competition.value}: {str(e)}")
        except Exception as e:
            logger.error(f"An unexpected error occurred while aggregating data for competition {competition.value}: {str(e)}")



async def aggregate_players_data():
    await mongo_client.initialize()
    ignore_clubs = ["11", "281", "31", "631", "148", "762", "985", "703", "405", "1237"]
    ignore_competitions = ["Premier League"]
    for competition in SupportedCompetition:
        # if competition.value in ignore_competitions:
        #     logger.info(f"Skipping competition: {competition.value}")
        #     continue
        logger.info(f"Starting player aggregation for competition: {competition.value}")
        clubs = await CompetitionDataAggregator.get_competition_clubs(
            competition_id=await CompetitionDataAggregator.get_competition_id(competition.value)
        )
        for club in clubs:
            # if club.id in ignore_clubs:
            #     logger.info(f"Skipping club ID {club.id} - {club.name}")
            #     continue
            players = await ClubsDataAggregator.get_club_players(club_id=club.id)
            logger.info(f"Found {len(players)} players for club ID {club.id} - {club.name}")
            for player in players:
                try:
                    await PlayersDataAggregator.save_player_metadata(player=player)
                    logger.info(f"Saved metadata for player ID {player.id} - {player.name}")
                except FailedExternalAPI as e:
                    logger.error(f"Failed to save data for player ID {player.id} - {player.name}: {str(e)}")
                except ResourceNotFound as e:
                    logger.error(f"Resource not found for player ID {player.id} - {player.name}: {str(e)}")
                except Exception as e:
                    logger.error(f"An unexpected error occurred while saving data for player ID {player.id} - {player.name}: {str(e)}")


