from datetime import datetime, timezone

from clients import Clients
from mongo.schemas import ClubsMetadata, League
from utils import hasher
from utils.endpoints import TransfermarktAPI
from utils.enums import SupportedCompetition

mongo_client = Clients.get_mongo_client()
http_client = Clients.get_http_client().get_http_client()


# class ClubsDataAggregator:
#     @staticmethod
#     async def get_competio

        
