from datetime import datetime
from logging import Logger
from typing import Literal

from fastapi import APIRouter, HTTPException, status

from backend.users import UserOperations
from configs import get_logger
from schemas.response import ApiResponse
from schemas.users import UserBalance

logger: Logger = get_logger(__name__)

router = APIRouter(
    prefix="/users",
    tags=["users"],
)


@router.post("/create", response_model=ApiResponse, status_code=status.HTTP_201_CREATED)
async def create_user(
    user_wallet: str | None = None,
    telegram_handle: str | None = None,
):
    """**Create a new user by at least one of wallet address or Telegram handle with an initial balance.**
    Inputs:
    - **user_wallet**: Wallet address of the user.
    - **telegram_handle**: Telegram handle of the user.
    Returns:
    - ApiResponse: Confirmation of user creation.
        - `success`: Indicates if the operation was successful.
        - `status_code`: HTTP status code of the response.
        - `message`: Confirmation message.
        - `data`: Details of the created user including user ID and initial balance.
            - `user_id`: Unique identifier for the user.
            - `balance`: Initial balance of the user.
    """
    if not user_wallet and not telegram_handle:
        logger.error(msg="At least one of wallet address or Telegram handle is required.")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="At least one of wallet address or Telegram handle is required.")
    try:
        user = await UserOperations.create_user_if_not_exists(user_wallet=user_wallet, telegram_handle=telegram_handle)

        return ApiResponse(
            success=True,
            status_code=status.HTTP_201_CREATED,    
            message="User created successfully.",
            data=user.model_dump(),
        )
    except ValueError as e:
        logger.warning(str(e))
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.warning(str(e))
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))

# @router.get("/balance", response_model=UserBalance, status_code=status.HTTP_200_OK)
# async def get_user_balance(user_id: str):
#     """**Fetch user balance by user ID.**
#     Inputs:
#     - **user_id**: Unique identifier for the user.
#     Returns:
#     - **UserBalance**: Balance information about the user.
#         - `user_id`: Unique identifier for the user.
#         - `balance`: Current balance of the user.
#     """
#     # Placeholder implementation
#     return UserBalance(
#         user_id=user_id,
#         balance=100.0
#     )


# @router.post("/balance/buy", response_model=UserBalance, status_code=status.HTTP_200_OK)
# async def buy_futstar_tokens(user_id: str, amount: float):
#     """**Buy Futstar tokens for a user.**
#     Inputs:
#     - **user_id**: Unique identifier for the user.
#     - **amount**: Amount of tokens to buy.
#     Returns:
#     - **ApiResponse**: Confirmation of token purchase.
#         - `success`: Indicates if the operation was successful.
#         - `status_code`: HTTP status code of the response.
#         - `message`: Confirmation message.
#         - `data`: Details of the updated balance.
#             - `user_id`: Unique identifier for the user.
#             - `balance`: Updated balance of the user after purchase.
#     """
#     # Placeholder implementation
#     new_balance = 100.0 + amount  # Assume initial balance is 100.0
#     return ApiResponse(
#         success=True,
#         status_code=status.HTTP_200_OK,    
#         message="Tokens purchased successfully.",
#         data=UserBalance(
#             user_id=user_id,
#             balance=new_balance
#         ).model_dump(),
#     )

# @router.post("/balance/sell", response_model=UserBalance, status_code=status.HTTP_200_OK)
# async def sell_futstar_tokens(user_id: str, amount: float):
#     """**Sell Futstar tokens for a user.**
#     Inputs:
#     - **user_id**: Unique identifier for the user.
#     - **amount**: Amount of tokens to sell.
#     Returns:
#     - **ApiResponse**: Confirmation of token sale.
#         - `success`: Indicates if the operation was successful.
#         - `status_code`: HTTP status code of the response.
#         - `message`: Confirmation message.
#         - `data`: Details of the updated balance.
#             - `user_id`: Unique identifier for the user.
#             - `balance`: Updated balance of the user after sale.
#     """
#     # Placeholder implementation
#     new_balance = 100.0 - amount  # Assume initial balance is 100.0
#     return ApiResponse(
#         success=True,
#         status_code=status.HTTP_200_OK,    
#         message="Tokens sold successfully.",
#         data=UserBalance(
#             user_id=user_id,
#             balance=new_balance
#         ).model_dump(),
#     )


