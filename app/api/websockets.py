import asyncio
import json
from uuid import UUID

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, WebSocketException

from configs import get_logger
from schemas.momentum import MomentumIndex, MomentumPositions, PositionPnlUpdate
from schemas.mongo.collections import PositionHistoryDB
from utils.calculate import calculate_pnl, next_second_time_in_match

logger = get_logger(__name__)
router = APIRouter(tags=["websockets"])

clients: dict[str, WebSocket] = {}







@router.websocket("/momentum/{match_id}/ws")
async def websocket_endpoint(websocket: WebSocket, match_id: str):
    await websocket.accept()
    with open(f"momentum_index_{match_id}.json", "r") as f:
        sample_data = json.load(f)
    print(f"Loaded momentum index data for match {match_id}.")
    clients[match_id] = websocket
    try:
        for item in sample_data:
            momentum = MomentumIndex(
                time_in_match=item["time_in_match"],
                momentum_value=item["momentum_index"],
                home_goals=item["home_goals"],
                away_goals=item["away_goals"]
            )
            await websocket.send_json(momentum.model_dump())
            await asyncio.sleep(1)
    except WebSocketDisconnect:
        clients.pop(match_id, None)
    except WebSocketException as e:
        clients.pop(match_id, None)
        await websocket.close(code=e.code)


@router.websocket("/position/{position_id}/ws")
async def position_websocket_endpoint(websocket: WebSocket, position_id: str):
    await websocket.accept()
    clients[position_id] = websocket
    # await websocket.send_json(f"Connected to position {position_id} updates.")
    try:
        position_db = await PositionHistoryDB.find_one(PositionHistoryDB.id == UUID(position_id))
        if not position_db:
            logger.error(f"Position with ID {position_id} not found.")
            await websocket.close(code=1000)
            return
        with open(f"momentum_index_{position_db.match_id}.json", "r") as f:
            sample_data = json.load(f)
        print("Loaded momentum index data for position updates.")
        new_data = [MomentumIndex(
            time_in_match=item["time_in_match"],
            momentum_value=item["momentum_index"]
        ) for item in sample_data]
        momentum_index_map: dict[str, float] = {item.time_in_match: item.momentum_value for item in new_data}
        time_duration = int(position_db.duration.replace("m", "")) * 60 if position_db.duration.find("m") != -1 else 30
        time_now = position_db.time_in_match_entry
        while time_duration > 0:
            time_duration -= 1
            time_now = await next_second_time_in_match(time_now)
            position_pnl = PositionPnlUpdate(
                position_id=position_id,
                pnl=await calculate_pnl(
                    entry=position_db.entry_value,
                    current=momentum_index_map.get(position_db.time_in_match_entry),
                    D=1 if position_db.type == "Long" else -1
                ),
                time_left=time_duration,
                current=momentum_index_map.get(time_now),
                entry=position_db.entry_value
            )
            await websocket.send_json(position_pnl.model_dump())
            await asyncio.sleep(1)
    except WebSocketDisconnect:
        clients.pop(position_id, None)
    except WebSocketException as e:
        clients.pop(position_id, None)
        await websocket.close(code=e.code)





    