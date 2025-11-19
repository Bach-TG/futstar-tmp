import asyncio
from datetime import datetime, timedelta, timezone
from typing import Literal

from fastapi import APIRouter, HTTPException, status

from backend.matches import MatchOperations
from hooks.error import ResourceNotFound
from schemas.matches import Event, MatchEvents, MatchMetadata, MatchStats, TeamStats

router = APIRouter(
    prefix="/matches",
    tags=["matches"],
)


@router.post("/refresh_matches_status", status_code=status.HTTP_204_NO_CONTENT)
async def refresh_matches_status():
    """**Trigger a refresh of all match statuses.**
    This endpoint initiates an asynchronous process to update the status of all matches
    in the system. It does not return any data but confirms that the refresh process has started.
    """
    ## Task run in background
    return

@router.get("/metadata", response_model=MatchMetadata, status_code=status.HTTP_200_OK)
async def get_match_metadata(match_id: str):
    """**Fetch match metadata by match ID.**
    Inputs:
    - **match_id**: Unique identifier for the match.
    Returns:
    - **MatchMetadata**: Metadata information about the match.
        - `status`: 'Scheduled', 'Live', or 'Ended'
        - `match_id`: Unique identifier for the match.
        - `home_team`: Name of the home team.
        - `away_team`: Name of the away team.
        - `competition`: Name of the competition.
        - `home_team_logo`: URL to the home team's logo.
        - `away_team_logo`: URL to the away team's logo.
        - `match_date`: Date and time of the match.
        - `home_team_score`: Current score of the home team (if status is 'Live' or 'Ended').
        - `away_team_score`: Current score of the away team (if status is 'Live' or 'Ended').
        - `time_in_match`: Current time in the match (if status is 'Live').
    """
    try:
        return await MatchOperations.get_match_metadata(match_id)
    except ResourceNotFound as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal server error")

# @router.get("/events", status_code=status.HTTP_200_OK)
# async def get_match_events(match_id: str):
#     """**Fetch match events by match ID.**
#     Inputs:
#     - **match_id**: Unique identifier for the match.
#     Returns:
#     - **MatchEvents**: Events that occurred during the match, keyed by minute.
#         - `events`: Dictionary where keys are minutes of the match and values are lists of events.
#             - Each event includes:
#                 - `event_type`: Type of event ('Goal', 'Yellow Card', 'Red Card', 'Substitution').
#                 - `team`: Team associated with the event.
#                 - `player`: Player involved in the event.
#     """
#     # Placeholder implementation
#     return MatchEvents(
#         events={
#             "15": [Event(event_type="Goal", team="Team A", player="Player 1")],
#             "30": [Event(event_type="Yellow Card", team="Team B", player="Player 2")]
#         }
#     )


# @router.get("/stats", status_code=status.HTTP_200_OK)
# async def get_match_stats(match_id: str):
#     """**Fetch match statistics by match ID.**
#     Inputs:
#     - **match_id**: Unique identifier for the match.
#     Returns:
#     - **MatchStats**: Statistical data about the match.
#         - `time_in_match`: Current time in the match (e.g., "45:00").
#         - `home_team_stats`: Statistics for the home team.
#             - `shots`: Number of shots.
#             - `shots_on_target`: Number of shots on target.
#             - `possession_percentage`: Percentage of possession.
#             - `passes`: Number of passes.
#             - `pass_accuracy`: Pass accuracy percentage.
#             - `fouls`: Number of fouls.
#             - `yellow_cards`: Number of yellow cards.
#             - `red_cards`: Number of red cards.
#             - `offsides`: Number of offsides.
#             - `corners`: Number of corners.
#         - `away_team_stats`: Statistics for the away team (same structure as home_team_stats).
#     """
#     # Placeholder implementation
#     home_stats = TeamStats(
#         shots=10,
#         shots_on_target=5,
#         possession_percentage=55.0,
#         passes=300,
#         pass_accuracy=85.0,
#         fouls=12,
#         yellow_cards=2,
#         red_cards=0,
#         offsides=3,
#         corners=4
#     )
#     away_stats = TeamStats(
#         shots=8,
#         shots_on_target=4,
#         possession_percentage=45.0,
#         passes=250,
#         pass_accuracy=80.0,
#         fouls=15,
#         yellow_cards=3,
#         red_cards=1,
#         offsides=2,
#         corners=5
#     )
#     return MatchStats(
#         time_in_match="45:00",
#         home_team_stats=home_stats,
#         away_team_stats=away_stats
#     )

@router.get("/all", response_model=dict[str, MatchMetadata], status_code=status.HTTP_200_OK)
async def get_all_matches(status: Literal["Scheduled", "Live", "Ended"] | None = None):
    """**Fetch all matches, optionally filtered by status.**
    Inputs:
    - **status**: (Optional) Filter matches by status ('Scheduled', 'Live', 'Ended').
    Returns:
    - **dict[str, MatchMetadata]**: Dictionary of match IDs to MatchMetadata objects.
        - Each MatchMetadata contains:
            - `status`: 'Scheduled', 'Live', or 'Ended'
            - `match_id`: Unique identifier for the match.
            - `home_team`: Name of the home team.
            - `away_team`: Name of the away team.
            - `competition`: Name of the competition.
            - `home_team_logo`: URL to the home team's logo.
            - `away_team_logo`: URL to the away team's logo.
            - `match_date`: Date and time of the match.
            - `home_team_score`: Current score of the home team (if status is 'Live or 'Ended').
            - `away_team_score`: Current score of the away team (if status is 'Live' or 'Ended').
            - `time_in_match`: Current time in the match (if status is 'Live').
    """
    matches = await MatchOperations.get_match(status)
    return {match.match_id: match for match in matches}
