import asyncio
from datetime import datetime, timezone
from typing import Literal
from uuid import UUID

from fastapi import APIRouter, HTTPException, status

from backend.momentum import MomentumOperations
from hooks.error import ResourceNotFound
from schemas.momentum import MomentumIndex, MomentumPositions, PositionPnlUpdate
from schemas.response import ApiResponse
from utils import hasher

router = APIRouter(
    prefix="/momentum",
    tags=["momentum"],
)




@router.get("/full_match_index", response_model=list[MomentumIndex], status_code=status.HTTP_200_OK)
async def get_momentum_index_full_match(match_id: str, time_interval: int | None = None):
    """**Fetch momentum index data for a specific match full match interval.**
    Inputs:
    - **match_id**: Unique identifier for the match.
    - ( Optional ) **time_interval**: Time interval in minutes to filter the momentum index data. If provided, only returns data points at the specified interval.
    Returns:
    - **list[MomentumIndex]**: List of MomentumIndex objects representing momentum over time.
        - Each MomentumIndex contains:
            - `time_in_match`: Time in the match (e.g., "45:00").
            - `momentum_value`: Momentum value at that time (e.g., 0.75 representing 75% momentum).
    """
    try:
        return await MomentumOperations.get_momentum_index_full_match(match_id)
    except ResourceNotFound:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Momentum index data for match ID {match_id} not found.")



@router.get("/positions", response_model=dict[datetime, MomentumPositions], status_code=status.HTTP_200_OK)
async def get_positions_history(user_id: str, match_id: str | None = None):
    """**Fetch user momentum positions by user ID (Long / Short).**
    Inputs:
    - **user_id**: Unique identifier for the user.
    - ( Optional ) **match_id**: Unique identifier for the match. If provided, filters positions for that match only, otherwise fetches all positions for the user.
    Returns:
    - **UserPositions**: Momentum positions held by the user.
        - `positions`: Dictionary of positions keyed by timestamp.
            - Each position includes:
                - `position_id`: Unique identifier for the position.
                - `type`: Type of position ('Long' or 'Short').
                - `duration`: Duration of the position ("30s", "1m", "2m", "3m", "5m", "10m").
                - `entry`: Entry momentum value of the position.
                - `pnl`: Profit and loss of the position.
                - `amount`: Amount of the position.
                - `timestamp`: Timestamp of the position.
                - `user_id`: Unique identifier for the user.
                - `match_id`: Unique identifier for the match.
                - `status`: Status of the position ("Open" or "Closed").
                - `time_in_match`: Time in match when the position was entered.
                - `bonus_points_rewarded`: Bonus points rewarded for this position.
    """
    return await MomentumOperations.get_positions_history(user_id, match_id)


@router.post("/positions", response_model=ApiResponse, status_code=status.HTTP_201_CREATED)
async def create_position(user_id: str, match_id: str, time_in_match: str, type: Literal['Long', 'Short'], entry: float, amount: float, duration: Literal["30s", "1m", "2m", "3m", "5m", "10m"] = "5m"):
    """**Create a new momentum position for a user (Long / Short).**
    Inputs:
    - **user_id**: Unique identifier for the user.
    - **match_id**: Unique identifier for the match.
    - **type**: Type of position ('Long' or 'Short').
    - **entry**: Entry of the position.
    - **amount**: Amount for the position.
    - **duration**: Duration of the position ("30s", "1m", "2m", "3m", "5m", "10m"), default is "5m".
    Returns:
    - ApiResponse: Confirmation of position creation.
        - `success`: Indicates if the operation was successful.
        - `status_code`: HTTP status code of the response.
        - `message`: Confirmation message.
        - `data`: Details of the created position including timestamp.
            - Each position includes:
                - `position_id`: Unique identifier for the position.
                - `pnl_percentage`: Current profit and loss percentage of the position.
                - `pnl_payout`: Current profit and loss payout of the position.
                - `time_left`: Time left for the position in seconds.
                - `current`: Current momentum value.
                - `entry`: Entry momentum value.
                - `bonus_points_rewarded`: Bonus points rewarded based on pnl percentage.
    """
    timestamp = datetime.now(timezone.utc)
    position_id = hasher.get_hash(f"{user_id}-{match_id}-{timestamp.isoformat()}")
    _ = asyncio.create_task(MomentumOperations.create_position(
        user_id=user_id,
        match_id=match_id,
        type=type,
        entry=entry,
        amount=amount,  
        duration=duration,
        timestamp=timestamp,
        position_id=position_id,
        time_in_match=time_in_match
    ))
    position_pnl = PositionPnlUpdate(
        position_id=str(position_id),
        pnl_percentage=0.0,
        pnl_payout=0.0,
        time_left=int(duration.replace("m", "")) * 60 if duration.find("m") != -1 else 30,
        current=entry,
        entry=entry,
        bonus_points_rewarded=0
    )
    return ApiResponse(
        success=True,
        status_code=status.HTTP_201_CREATED,
        message="Position created successfully.",
        data=position_pnl.model_dump()
    )