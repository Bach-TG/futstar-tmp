from typing import Literal

from clients import Clients
from configs import get_logger
from schemas.mongo.collections import UserMetadataDB
from schemas.users import UserBalance

logger = get_logger(__name__)

mongo_client = Clients.get_mongo_client()



class UserOperations:
    @staticmethod
    async def create_user_if_not_exists(
        user_wallet: str | None = None,
        telegram_handle: str | None = None
    ) -> UserBalance:
        if not user_wallet and not telegram_handle:
            logger.error(msg="At least one of wallet address or Telegram handle is required.")
            raise ValueError("At least one of wallet address or Telegram handle is required.")

        filter_query: list = []
        if user_wallet:
            _ = filter_query.append(UserMetadataDB.wallet_address == user_wallet)
        if telegram_handle:
            _ = filter_query.append(UserMetadataDB.telegram_handle == telegram_handle)

        user = await UserMetadataDB.find_one(*filter_query)

        if not user:
            user = UserMetadataDB(
                wallet_address=user_wallet,
                telegram_handle=telegram_handle,
                balance=0.0
            )
            await user.insert()
            logger.info(f"Created new user with wallet: {user_wallet} and Telegram handle: {telegram_handle}")

        return UserBalance(
            user_id=str(user.id),
            balance=user.balance,
            wallet_address=user.wallet_address,
            telegram_handle=user.telegram_handle,
        )
