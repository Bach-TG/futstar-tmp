from datetime import datetime

from fastapi import APIRouter, status

from schemas.matches import Event, MatchEvents, MatchMetadata, MatchStats, TeamStats

router = APIRouter(
    prefix="/matches",
    tags=["matches"],
)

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
    # Placeholder implementation
    return MatchMetadata(
        status="Scheduled",
        match_id=match_id,
        home_team="Team A",
        away_team="Team B",
        competition="Premier League",
        home_team_logo="http://example.com/team_a_logo.png",
        away_team_logo="http://example.com/team_b_logo.png",
        match_date="2024-09-01T15:00:00Z",
        home_team_score=None,
        away_team_score=None
    )

@router.get("/events", status_code=status.HTTP_200_OK)
async def get_match_events(match_id: str):
    """**Fetch match events by match ID.**
    Inputs:
    - **match_id**: Unique identifier for the match.
    Returns:
    - **MatchEvents**: Events that occurred during the match, keyed by minute.
        - `events`: Dictionary where keys are minutes of the match and values are lists of events.
            - Each event includes:
                - `event_type`: Type of event ('Goal', 'Yellow Card', 'Red Card', 'Substitution').
                - `team`: Team associated with the event.
                - `player`: Player involved in the event.
    """
    # Placeholder implementation
    return MatchEvents(
        events={
            "15": [Event(event_type="Goal", team="Team A", player="Player 1")],
            "30": [Event(event_type="Yellow Card", team="Team B", player="Player 2")]
        }
    )


@router.get("/stats", status_code=status.HTTP_200_OK)
async def get_match_stats(match_id: str):
    """**Fetch match statistics by match ID.**
    Inputs:
    - **match_id**: Unique identifier for the match.
    Returns:
    - **MatchStats**: Statistical data about the match.
        - `time_in_match`: Current time in the match (e.g., "45:00").
        - `home_team_stats`: Statistics for the home team.
            - `shots`: Number of shots.
            - `shots_on_target`: Number of shots on target.
            - `possession_percentage`: Percentage of possession.
            - `passes`: Number of passes.
            - `pass_accuracy`: Pass accuracy percentage.
            - `fouls`: Number of fouls.
            - `yellow_cards`: Number of yellow cards.
            - `red_cards`: Number of red cards.
            - `offsides`: Number of offsides.
            - `corners`: Number of corners.
        - `away_team_stats`: Statistics for the away team (same structure as home_team_stats).
    """
    # Placeholder implementation
    home_stats = TeamStats(
        shots=10,
        shots_on_target=5,
        possession_percentage=55.0,
        passes=300,
        pass_accuracy=85.0,
        fouls=12,
        yellow_cards=2,
        red_cards=0,
        offsides=3,
        corners=4
    )
    away_stats = TeamStats(
        shots=8,
        shots_on_target=4,
        possession_percentage=45.0,
        passes=250,
        pass_accuracy=80.0,
        fouls=15,
        yellow_cards=3,
        red_cards=1,
        offsides=2,
        corners=5
    )
    return MatchStats(
        time_in_match="45:00",
        home_team_stats=home_stats,
        away_team_stats=away_stats
    )

@router.get("/scheduled", response_model=dict[datetime, MatchMetadata], status_code=status.HTTP_200_OK)
async def get_scheduled_matches():
    """**Fetch all scheduled matches.**
    Returns:
    - **dict[datetime, MatchMetadata]**: Dictionary of scheduled matches keyed by match date.
        - Each value is a MatchMetadata object containing details about the match.
            - `status`: 'Scheduled'
            - `match_id`: Unique identifier for the match.
            - `home_team`: Name of the home team.
            - `away_team`: Name of the away team.
            - `competition`: Name of the competition.
            - `home_team_logo`: URL to the home team's logo.
            - `away_team_logo`: URL to the away team's logo.
            - `match_date`: Date and time of the match.
    """
    # Placeholder implementation
    from datetime import datetime, timedelta

    match1 = MatchMetadata(
        status="Scheduled",
        match_id="match_1",
        home_team="Team A",
        away_team="Team B",
        competition="Premier League",
        home_team_logo="http://example.com/team_a_logo.png",
        away_team_logo="http://example.com/team_b_logo.png",
        match_date=(datetime.utcnow() + timedelta(days=1)).isoformat() + "Z",
        home_team_score=None,
        away_team_score=None
    )
    match2 = MatchMetadata(
        status="Scheduled",
        match_id="match_2",
        home_team="Team C",
        away_team="Team D",
        competition="La Liga",
        home_team_logo="http://example.com/team_c_logo.png",
        away_team_logo="http://example.com/team_d_logo.png",
        match_date=(datetime.utcnow() + timedelta(days=2)).isoformat() + "Z",
        home_team_score=None,
        away_team_score=None
    )

    return {
        datetime.utcnow() + timedelta(days=1): match1,
        datetime.utcnow() + timedelta(days=2): match2
    }

@router.get("/live", response_model=dict[str, MatchMetadata], status_code=status.HTTP_200_OK)
async def get_live_matches():
    """**Fetch all live matches.**
    Returns:
    - **dict[str, MatchMetadata]**: Dictionary of live matches keyed by match ID.
        - Each value is a MatchMetadata object containing details about the match.
            - `status`: 'Live'
            - `match_id`: Unique identifier for the match.
            - `home_team`: Name of the home team.
            - `away_team`: Name of the away team.
            - `competition`: Name of the competition.
            - `home_team_logo`: URL to the home team's logo.
            - `away_team_logo`: URL to the away team's logo.
            - `match_date`: Date and time of the match.
            - `home_team_score`: Current score of the home team.
            - `away_team_score`: Current score of the away team.
            - `time_in_match`: Current time in the match.
    """
    # Placeholder implementation
    match_live = MatchMetadata(
        status="Live",
        match_id="match_live_1",
        home_team="Team E",
        away_team="Team F",
        competition="Serie A",
        home_team_logo="http://example.com/team_e_logo.png",
        away_team_logo="http://example.com/team_f_logo.png",
        match_date="2024-09-01T15:00:00Z",
        home_team_score=1,
        away_team_score=0,
        time_in_match="45+1"
    )

    return {
        "match_live_1": match_live
    }


@router.get("/ended", response_model=dict[str, MatchMetadata], status_code=status.HTTP_200_OK)
async def get_ended_matches():
    """**Fetch all ended matches.**
    Returns:
    - **dict[str, MatchMetadata]**: Dictionary of ended matches keyed by match ID.
        - Each value is a MatchMetadata object containing details about the match.
            - `status`: 'Ended'
            - `match_id`: Unique identifier for the match.
            - `home_team`: Name of the home team.
            - `away_team`: Name of the away team.
            - `competition`: Name of the competition.
            - `home_team_logo`: URL to the home team's logo.
            - `away_team_logo`: URL to the away team's logo.
            - `match_date`: Date and time of the match.
            - `home_team_score`: Final score of the home team.
            - `away_team_score`: Final score of the away team.
    """
    # Placeholder implementation
    match_ended = MatchMetadata(
        status="Ended",
        match_id="match_ended_1",
        home_team="Team G",
        away_team="Team H",
        competition="Bundesliga",
        home_team_logo="http://example.com/team_g_logo.png",
        away_team_logo="http://example.com/team_h_logo.png",
        match_date="2024-08-30T15:00:00Z",
        home_team_score=2,
        away_team_score=2
    )

    return {
        "match_ended_1": match_ended
    }


@router.get("/all", response_model=dict[str, MatchMetadata], status_code=status.HTTP_200_OK)
async def get_all_matches():
    """**Fetch all matches regardless of status.**
    Returns:
    - **dict[str, MatchMetadata]**: Dictionary of all matches keyed by match ID.
        - Each value is a MatchMetadata object containing details about the match.
            - `status`: 'Scheduled', 'Live', or 'Ended'
            - `match_id`: Unique identifier for the match.
            - `home_team`: Name of the home team.
            - `away_team`: Name of the away team.
            - `competition`: Name of the competition.
            - `home_team_logo`: URL to the home team's logo.
            - `away_team_logo`: URL to the away team's logo.
            - `match_date`: Date and time of the match.
            - `home_team_score`: Score of the home team (if applicable).
            - `away_team_score`: Score of the away team (if applicable).
            - `time_in_match`: Current time in the match (if status is 'Live').
    """
    # Placeholder implementation
    match1 = MatchMetadata(
        status="Scheduled",
        match_id="match_1",
        home_team="Team A",
        away_team="Team B",
        competition="Premier League",
        home_team_logo="http://example.com/team_a_logo.png",
        away_team_logo="http://example.com/team_b_logo.png",
        match_date="2024-09-01T15:00:00Z",
        home_team_score=None,
        away_team_score=None
    )
    match2 = MatchMetadata(
        status="Live",
        match_id="match_live_1",
        home_team="Team E",
        away_team="Team F",
        competition="Serie A",
        home_team_logo="http://example.com/team_e_logo.png",
        away_team_logo="http://example.com/team_f_logo.png",
        match_date="2024-09-01T15:00:00Z",
        home_team_score=1,
        away_team_score=0
    )
    match3 = MatchMetadata(
        status="Ended",
        match_id="match_ended_1",
        home_team="Team G",
        away_team="Team H",
        competition="Bundesliga",
        home_team_logo="http://example.com/team_g_logo.png",
        away_team_logo="http://example.com/team_h_logo.png",
        match_date="2024-08-30T15:00:00Z",
        home_team_score=2,
        away_team_score=2
    )

    return {
        "match_1": match1,
        "match_live_1": match2,
        "match_ended_1": match3
    }






