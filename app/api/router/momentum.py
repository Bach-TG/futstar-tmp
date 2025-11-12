from fastapi import APIRouter, status

from schemas.momentum import MomentumIndex

router = APIRouter(
    prefix="/momentum",
    tags=["momentum"],
)


# @router.get("/5m", response_model=list[MomentumIndex], status_code=status.HTTP_200_OK)
# async def get_momentum_index_5m(match_id: str):
#     """**Fetch momentum index data for a specific match 5 minutes interval.**
#     Inputs:
#     - **match_id**: Unique identifier for the match.
#     Returns:
#     - **list[MomentumIndex]**: List of MomentumIndex objects representing momentum over time.
#         - Each MomentumIndex contains:
#             - `time_in_match`: Time in the match (e.g., "45:00").
#             - `momentum_value`: Momentum value at that time (e.g., 0.75 representing 75% momentum).
#     """
#     # Placeholder implementation
#     sample_data = [
#         MomentumIndex(time_in_match="00:00", momentum_value=50.0),
#         MomentumIndex(time_in_match="00:03", momentum_value=60.0),
#         MomentumIndex(time_in_match="00:07", momentum_value=40.0),
#         MomentumIndex(time_in_match="00:09", momentum_value=70.0),
#         MomentumIndex(time_in_match="00:12", momentum_value=65.0),
#         MomentumIndex(time_in_match="00:15", momentum_value=80.0),
#         MomentumIndex(time_in_match="00:16", momentum_value=75.0),
#     ]
#     return sample_data

# @router.get("/10m", response_model=list[MomentumIndex], status_code=status.HTTP_200_OK)
# async def get_momentum_index_10m(match_id: str):
#     """**Fetch momentum index data for a specific match 10 minutes interval.**
#     Inputs:
#     - **match_id**: Unique identifier for the match.
#     Returns:
#     - **list[MomentumIndex]**: List of MomentumIndex objects representing momentum over time.
#         - Each MomentumIndex contains:
#             - `time_in_match`: Time in the match (e.g., "45:00").
#             - `momentum_value`: Momentum value at that time (e.g., 0.75 representing 75% momentum).
#     """
#     # Placeholder implementation
#     sample_data = [
#         MomentumIndex(time_in_match="00:00", momentum_value=50.0),
#         MomentumIndex(time_in_match="00:10", momentum_value=55.0),
#         MomentumIndex(time_in_match="00:20", momentum_value=60.0),
#         MomentumIndex(time_in_match="00:30", momentum_value=65.0),
#         MomentumIndex(time_in_match="00:40", momentum_value=70.0),
#         MomentumIndex(time_in_match="00:50", momentum_value=75.0),
#         MomentumIndex(time_in_match="01:00", momentum_value=80.0),
#     ]
#     return sample_data


@router.get("/full_matches", response_model=list[MomentumIndex], status_code=status.HTTP_200_OK)
async def get_momentum_index_full_match(match_id: str):
    """**Fetch momentum index data for a specific match full match interval.**
    Inputs:
    - **match_id**: Unique identifier for the match.
    Returns:
    - **list[MomentumIndex]**: List of MomentumIndex objects representing momentum over time.
        - Each MomentumIndex contains:
            - `time_in_match`: Time in the match (e.g., "45:00").
            - `momentum_value`: Momentum value at that time (e.g., 0.75 representing 75% momentum).
    """
    # Placeholder implementation
    sample_data = []
    with open("momentum_index_filled.json", "r") as f:
        import json
        data = json.load(f)
        for entry in data:
            sample_data.append(MomentumIndex(
                time_in_match=entry["time_in_match"],
                momentum_value=entry["momentum_value"]
            ))
    return sample_data