from datetime import datetime
from typing import Literal

from fastapi import APIRouter, status

from backend.users import UserOperations
from schemas.response import ApiResponse
from schemas.users import UserMetadata

router = APIRouter(
    prefix="/users",
    tags=["users"],
)


@router.post("/create", response_model=ApiResponse, status_code=status.HTTP_201_CREATED)
async def create_user(user_wallet: str | None = None, telegram_handle: str | None = None):
    """**Create a new user with an initial balance.**
    Inputs:
    - **user_wallet**: Wallet address of the user.
    - ( Optional ) **telegram_handle**: Telegram handle of the user.
    Returns:
    - ApiResponse: Confirmation of user creation.
        - `success`: Indicates if the operation was successful.
        - `status_code`: HTTP status code of the response.
        - `message`: Confirmation message.
        - `data`: Details of the created user including user ID and initial balance.
            - `user_id`: Unique identifier for the user.
            - `balance`: Initial balance of the user.
            - `wallet_address`: Wallet address of the user.
            - `telegram_handle`: Telegram handle of the user (if provided).
            - `bonus_points`: Bonus points awarded to the user (default is 0).
    """
    user = await UserOperations.create_user_if_not_exists(user_wallet, telegram_handle)
    return ApiResponse(
        success=True,
        status_code=status.HTTP_201_CREATED,    
        message="User created successfully.",
        data=user.model_dump(),
    )


@router.get("/metadata", response_model=UserMetadata, status_code=status.HTTP_200_OK)
async def get_user_metadata(user_id: str):
    """**Fetch user metadata by user ID.**
    Inputs:
    - **user_id**: Unique identifier for the user.
    Returns:
    - **UserMetadata**: Metadata information about the user.
        - `user_id`: Unique identifier for the user.
        - `balance`: Current balance of the user.
        - `wallet_address`: Wallet address of the user.
        - `telegram_handle`: Telegram handle of the user (if available).
        - `bonus_points`: Bonus points awarded to the user.
    """
    # return await UserOperations.get_user_metadata(user_id)
    return UserMetadata(
        user_id="9cfd5d25-f291-4685-be42-09662a2200e1",
        balance=0.0,
        wallet_address="0x1234567890abcdef",
        telegram_handle="@exampleuser",
        bonus_points=0,
    )
