from typing import Literal

from clients import Clients
from configs import get_logger
from schemas.mongo.collections import UserMetadataDB
from schemas.users import UserMetadata

logger = get_logger(__name__)

mongo_client = Clients.get_mongo_client()



class UserOperations:
    @staticmethod
    async def create_user_if_not_exists(user_wallet: str | None = None, telegram_handle: str | None = None) -> UserMetadata:
        user = await UserMetadataDB.find_one(UserMetadataDB.wallet_address == user_wallet)
        if not user:
            user = UserMetadataDB(
                wallet_address=user_wallet,
                balance=0.0,
                bonus_points=0.0,
                telegram_handle=telegram_handle,
            )
            await user.insert()
            logger.info(f"Created new user with wallet: {user_wallet}")
        return UserMetadata(
            user_id=str(user.id),
            balance=user.balance,
            wallet_address=user.wallet_address,
            telegram_handle=user.telegram_handle,
            bonus_points=user.bonus_points,
        )


    
