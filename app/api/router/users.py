from datetime import datetime
from typing import Literal

from fastapi import APIRouter, status

from backend.users import UserOperations
from schemas.response import ApiResponse
from schemas.users import UserBalance

router = APIRouter(
    prefix="/users",
    tags=["users"],
)


@router.post("/create", response_model=ApiResponse, status_code=status.HTTP_201_CREATED)
async def create_user(user_wallet: str):
    """**Create a new user with an initial balance.**
    Inputs:
    - **user_wallet**: Wallet address of the user.
    Returns:
    - ApiResponse: Confirmation of user creation.
        - `success`: Indicates if the operation was successful.
        - `status_code`: HTTP status code of the response.
        - `message`: Confirmation message.
        - `data`: Details of the created user including user ID and initial balance.
            - `user_id`: Unique identifier for the user.
            - `balance`: Initial balance of the user.
    """
    user = await UserOperations.create_user_if_not_exists(user_wallet)
    return ApiResponse(
        success=True,
        status_code=status.HTTP_201_CREATED,    
        message="User created successfully.",
        data=user.model_dump(),
    )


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


