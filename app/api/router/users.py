from datetime import datetime

from fastapi import APIRouter, status

from schemas.users import MomentumPositions, UserBalance

router = APIRouter(
    prefix="/users",
    tags=["users"],
)


@router.post("/", response_model=UserBalance, status_code=status.HTTP_201_CREATED)
async def create_user(user_wallet: str):
    """**Create a new user with an initial balance.**
    Inputs:
    - **user_wallet**: Wallet address of the user.
    Returns:
    - **UserBalance**: Balance information about the newly created user.
        - `user_id`: Unique identifier for the user.
        - `balance`: Initial balance of the user (default is 0.0).
    """
    # Placeholder implementation
    return UserBalance(
        user_id="new_user_id",
        balance=0.0
    )


@router.get("/{user_id}/balance", response_model=UserBalance, status_code=status.HTTP_200_OK)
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


@router.post("/{user_id}/balance/buy", response_model=UserBalance, status_code=status.HTTP_200_OK)
async def buy_futstar_tokens(user_id: str, amount: float):
    """**Buy Futstar tokens for a user.**
    Inputs:
    - **user_id**: Unique identifier for the user.
    - **amount**: Amount of tokens to buy.
    Returns:
    - **UserBalance**: Updated balance information about the user.
        - `user_id`: Unique identifier for the user.
        - `balance`: Updated balance of the user after purchase.
    """
    # Placeholder implementation
    new_balance = 100.0 + amount  # Assume initial balance is 100.0
    return UserBalance(
        user_id=user_id,
        balance=new_balance
    )

@router.post("/{user_id}/balance/sell", response_model=UserBalance, status_code=status.HTTP_200_OK)
async def sell_futstar_tokens(user_id: str, amount: float):
    """**Sell Futstar tokens for a user.**
    Inputs:
    - **user_id**: Unique identifier for the user.
    - **amount**: Amount of tokens to sell.
    Returns:
    - **UserBalance**: Updated balance information about the user.
        - `user_id`: Unique identifier for the user.
        - `balance`: Updated balance of the user after sale.
    """
    # Placeholder implementation
    new_balance = 100.0 - amount  # Assume initial balance is 100.0
    return UserBalance(
        user_id=user_id,
        balance=new_balance
    )


@router.get("/{user_id}/positions", response_model=dict[datetime, MomentumPositions], status_code=status.HTTP_200_OK)
async def get_user_positions(user_id: str):
    """**Fetch user momentum positions by user ID.**
    Inputs:
    - **user_id**: Unique identifier for the user.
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