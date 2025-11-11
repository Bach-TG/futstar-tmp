from datetime import datetime
from typing import Literal
from fastapi import APIRouter, status

from schemas.users import MomentumPositions, UserBalance

from schemas.response import ApiResponse

router = APIRouter(
    prefix="/users",
    tags=["users"],
)


@router.post("/create", response_model=UserBalance, status_code=status.HTTP_201_CREATED)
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
    # Placeholder implementation
    return ApiResponse(
        success=True,
        status_code=status.HTTP_201_CREATED,    
        message="User created successfully.",
        data={
            "user_id": "user123",
            "balance": 0.0
        }
    )


@router.get("/balance", response_model=UserBalance, status_code=status.HTTP_200_OK)
async def get_user_balance(user_id: str):
    """**Fetch user balance by user ID.**
    Inputs:
    - **user_id**: Unique identifier for the user.
    Returns:
    - **UserBalance**: Balance information about the user.
        - `user_id`: Unique identifier for the user.
        - `balance`: Current balance of the user.
    """
    # Placeholder implementation
    return UserBalance(
        user_id=user_id,
        balance=100.0
    )


@router.post("/balance/buy", response_model=UserBalance, status_code=status.HTTP_200_OK)
async def buy_futstar_tokens(user_id: str, amount: float):
    """**Buy Futstar tokens for a user.**
    Inputs:
    - **user_id**: Unique identifier for the user.
    - **amount**: Amount of tokens to buy.
    Returns:
    - **ApiResponse**: Confirmation of token purchase.
        - `success`: Indicates if the operation was successful.
        - `status_code`: HTTP status code of the response.
        - `message`: Confirmation message.
        - `data`: Details of the updated balance.
            - `user_id`: Unique identifier for the user.
            - `balance`: Updated balance of the user after purchase.
    """
    # Placeholder implementation
    new_balance = 100.0 + amount  # Assume initial balance is 100.0
    return ApiResponse(
        success=True,
        status_code=status.HTTP_200_OK,    
        message="Tokens purchased successfully.",
        data=UserBalance(
            user_id=user_id,
            balance=new_balance
        ).model_dump(),
    )

@router.post("/balance/sell", response_model=UserBalance, status_code=status.HTTP_200_OK)
async def sell_futstar_tokens(user_id: str, amount: float):
    """**Sell Futstar tokens for a user.**
    Inputs:
    - **user_id**: Unique identifier for the user.
    - **amount**: Amount of tokens to sell.
    Returns:
    - **ApiResponse**: Confirmation of token sale.
        - `success`: Indicates if the operation was successful.
        - `status_code`: HTTP status code of the response.
        - `message`: Confirmation message.
        - `data`: Details of the updated balance.
            - `user_id`: Unique identifier for the user.
            - `balance`: Updated balance of the user after sale.
    """
    # Placeholder implementation
    new_balance = 100.0 - amount  # Assume initial balance is 100.0
    return ApiResponse(
        success=True,
        status_code=status.HTTP_200_OK,    
        message="Tokens sold successfully.",
        data=UserBalance(
            user_id=user_id,
            balance=new_balance
        ).model_dump(),
    )


@router.get("/positions", response_model=dict[datetime, MomentumPositions], status_code=status.HTTP_200_OK)
async def get_user_positions(user_id: str, match_id: str):
    """**Fetch user momentum positions by user ID (Long / Short).**
    Inputs:
    - **user_id**: Unique identifier for the user.
    - **match_id**: Unique identifier for the match.
    Returns:
    - **UserPositions**: Momentum positions held by the user.
        - `positions`: Dictionary of positions keyed by timestamp.
            - Each position includes:
                - `type`: Type of position ('Long' or 'Short').
                - `duration`: Duration of the position in seconds.
                - `entry_price`: Entry price of the position.
                - `pnl`: Profit and loss of the position.
    """
    # Placeholder implementation
    sample_position = MomentumPositions(
        type='Long',
        duration=3600,
        entry_price=50.0,
        pnl=5.0
    )
    return {
        datetime.utcnow(): sample_position
    }


@router.post("/positions", response_model=dict[datetime, MomentumPositions], status_code=status.HTTP_201_CREATED)
async def create_user_position(user_id: str, match_id: str, type: Literal['Long', 'Short'], entry_price: float, duration: Literal["3m", "5m", "10m"] = "5m"):
    """**Create a new momentum position for a user (Long / Short).**
    Inputs:
    - **user_id**: Unique identifier for the user.
    - **match_id**: Unique identifier for the match.
    - **type**: Type of position ('Long' or 'Short').
    - **entry_price**: Entry price of the position.
    Returns:
    - ApiResponse: Confirmation of position creation.
        - `success`: Indicates if the operation was successful.
        - `status_code`: HTTP status code of the response.
        - `message`: Confirmation message.
        - `data`: Details of the created position including timestamp.
            - Each position includes:
                - `type`: Type of position ('Long' or 'Short').
                - `duration`: Duration of the position in seconds.
                - `entry_price`: Entry price of the position.
                - `pnl`: Profit and loss of the position.
    """
    # Placeholder implementation
    new_position = MomentumPositions(
        type=type,
        duration=0,
        entry_price=entry_price,
        pnl=0.0
    )
    return ApiResponse(
        success=True,
        status_code=status.HTTP_201_CREATED,    
        message="Position created successfully.",
        data={
            str(datetime.utcnow()): {
                "type": new_position.type,
                "duration": new_position.duration,
                "entry_price": new_position.entry_price,
                "pnl": new_position.pnl
            }
        }
    )