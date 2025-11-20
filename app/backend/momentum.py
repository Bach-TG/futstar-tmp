import json
from datetime import datetime
from typing import Literal
from uuid import UUID

from beanie.operators import And

from clients import Clients
from configs import get_logger
from hooks.error import ResourceNotFound
from schemas.momentum import MomentumIndex, MomentumPositions
from schemas.mongo.collections import PositionHistoryDB

logger = get_logger(__name__)
mongo_client = Clients.get_mongo_client()


class MomentumOperations:
    @staticmethod
    async def get_momentum_index_full_match(match_id: str) -> list[MomentumIndex]:
        try:
            # Implementation to fetch momentum index data for a specific match full match interval
            with open(f"momentum_index_{match_id}.json", "r") as f:
                data = json.load(f)
            result = []
            for item in data:
                result.append(MomentumIndex(
                    time_in_match=item["time_in_match"],
                    momentum_value=item["momentum_index"],
                    home_goals=item.get("home_goals"),
                    away_goals=item.get("away_goals")
                ))
                if item["time_in_match"] == "10:09":
                    break
            return result
        except ResourceNotFound:
            logger.error(f"Momentum index data for match ID {match_id} not found.")
            raise ResourceNotFound(f"Momentum index data for match ID {match_id} not found.")

    @staticmethod
    async def get_positions_history(user_id: str, match_id: str | None = None) -> dict[datetime, MomentumPositions]:
        if match_id:
            positions_cursor = PositionHistoryDB.find(
                And(PositionHistoryDB.user_id == user_id, PositionHistoryDB.match_id == match_id)
            )
        else: 
            positions_cursor = PositionHistoryDB.find(
                PositionHistoryDB.user_id == user_id
            )
        positions: dict[datetime, MomentumPositions] = {}
        async for position in positions_cursor:
            positions[position.timestamp] = MomentumPositions(
                position_id=str(position.id),
                type=position.type,
                duration=position.duration,
                entry=position.entry_value,
                pnl=position.pnl,
                amount=position.amount,
                timestamp=position.timestamp,
                user_id=position.user_id,
                match_id=position.match_id,
                status=position.status,
                time_in_match=position.time_in_match_entry,
                bonus_points_rewarded=position.bonus_points_rewarded
            )
        return positions

    @staticmethod
    async def create_position(user_id: str, match_id: str, time_in_match: str, type: str, entry: float, amount: float, duration: Literal["30s", "1m", "2m", "3m", "5m", "10m"], timestamp: datetime, position_id: UUID) -> None:
        position = PositionHistoryDB(
            id=position_id,
            user_id=user_id,
            match_id=match_id,
            type=type,
            duration=duration,
            entry_value=entry,
            amount=amount,
            pnl=0.0,
            time_in_match_entry=time_in_match,
            timestamp=timestamp,
            status="Open"
        )
        await position.insert()
        logger.info(f"Created new position for user {user_id} on match {match_id}")


    @staticmethod
    async def closed_position(position_id: str, pnl: float) -> None:
        position = await PositionHistoryDB.find_one(PositionHistoryDB.id == UUID(position_id))
        if not position:
            logger.error(f"Position with ID {position_id} not found.")
            raise ResourceNotFound(f"Position with ID {position_id} not found.")
        position.pnl = pnl
        position.status = "Closed"
        await position.save()
        logger.info(f"Closed position {position_id} with PnL {pnl}.")