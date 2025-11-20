import asyncio
import json
from pathlib import Path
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
    clients[match_id] = websocket
    
    try:
        file_path = Path(f"momentum_index_{match_id}.json")
        
        if not file_path.exists():
            logger.error(f"File not found: {file_path}")
            await websocket.send_json({
                "error": f"Momentum data not found for match {match_id}"
            })
            await websocket.close(code=1008)  # Policy violation
            return
            
        with open(file_path, "r") as f:
            sample_data = json.load(f)
            
        logger.info(f"Loaded momentum index data for match {match_id}.")
        is_print = False
        
        for item in sample_data:
            momentum = MomentumIndex(
                time_in_match=item["time_in_match"],
                momentum_value=item["momentum_index"],
                home_goals=item["home_goals"],
                away_goals=item["away_goals"]
            )
            if momentum.time_in_match == "10:10":
                is_print = True
            if is_print:
                await websocket.send_json(momentum.model_dump())
                await asyncio.sleep(1)
            
    except WebSocketDisconnect:
        logger.info(f"WebSocket disconnected for match {match_id}")
    except json.JSONDecodeError as e:
        logger.error(f"JSON decode error for match {match_id}: {e}")
        await websocket.send_json({"error": "Invalid JSON data"})
        await websocket.close(code=1008)
    except Exception as e:
        logger.error(f"Unexpected error in momentum websocket: {e}", exc_info=True)
        try:
            await websocket.send_json({"error": str(e)})
            await websocket.close(code=1011)  # Internal error
        except:
            pass
    finally:
        clients.pop(match_id, None)
        logger.info(f"Cleaned up client for match {match_id}")


@router.websocket("/position/{position_id}/ws")
async def position_websocket_endpoint(websocket: WebSocket, position_id: str):
    await websocket.accept()
    
    try:
        # Validate UUID format first
        try:
            position_uuid = UUID(position_id)
        except ValueError as e:
            logger.error(f"Invalid UUID format: {position_id}")
            await websocket.send_json({
                "error": f"Invalid position ID format: {position_id}"
            })
            await websocket.close(code=1008)  # Policy violation
            return
        
        # Add to clients after validation
        clients[position_id] = websocket
        logger.info(f"WebSocket connected for position {position_id}")
        
        # Query database
        position_db = await PositionHistoryDB.find_one(
            PositionHistoryDB.id == position_uuid
        )
        
        if not position_db:
            logger.error(f"Position with ID {position_id} not found in database.")
            await websocket.send_json({
                "error": f"Position {position_id} not found"
            })
            await websocket.close(code=1008)
            return
        time_left_fix = 28
        
        # Check if file exists
        file_path = Path(f"momentum_index_{position_db.match_id}.json")
        if not file_path.exists():
            logger.error(f"Momentum file not found: {file_path}")
            await websocket.send_json({
                "error": f"Momentum data not found for match {position_db.match_id}"
            })
            await websocket.close(code=1008)
            return
        
        # Load momentum data
        with open(file_path, "r") as f:
            sample_data = json.load(f)
        
        logger.info(f"Loaded momentum index data for position {position_id}")
        
        # Build momentum index map
        new_data = [
            MomentumIndex(
                time_in_match=item["time_in_match"],
                momentum_value=item["momentum_index"]
            ) for item in sample_data
        ]
        momentum_index_map: dict[str, float] = {
            item.time_in_match: item.momentum_value for item in new_data
        }
        
        # Parse duration
        time_duration = (
            int(position_db.duration.replace("m", "")) * 60 
            if position_db.duration.find("m") != -1 
            else 30
        )
        time_duration = time_left_fix
        time_now = position_db.time_in_match_entry
        
        # Stream position updates
        while time_duration > 0:
            time_duration -= 1
            time_now = await next_second_time_in_match(time_now)
            
            current_momentum = momentum_index_map.get(time_now)
            if current_momentum is None:
                logger.warning(f"No momentum data for time {time_now}")
                current_momentum = position_db.entry_value

            pnl_percentage = await calculate_pnl(
                entry=position_db.entry_value,
                current=current_momentum,
                D=1 if position_db.type == "Long" else -1
            ) * 100
            pnl_payout = (pnl_percentage / 100.0) * position_db.amount
            
            position_pnl = PositionPnlUpdate(
                position_id=position_id,
                pnl_percentage=pnl_percentage,
                pnl_payout=pnl_payout,
                time_left=time_duration,
                current=current_momentum,
                entry=position_db.entry_value,
                bonus_points_rewarded=pnl_percentage
            )
            
            await websocket.send_json(position_pnl.model_dump())
            await asyncio.sleep(1)
        
        # Close gracefully after streaming all data
        await websocket.close(code=1000)
        logger.info(f"Position {position_id} stream completed successfully")
        # position_db.status = "Closed"
        # await position_db.save()
        
    except WebSocketDisconnect:
        logger.info(f"Client disconnected for position {position_id}")
    except json.JSONDecodeError as e:
        logger.error(f"JSON decode error: {e}")
        try:
            await websocket.send_json({"error": "Invalid JSON data"})
            await websocket.close(code=1008)
        except:
            pass
    except FileNotFoundError as e:
        logger.error(f"File not found: {e}")
        try:
            await websocket.send_json({"error": "Required data file not found"})
            await websocket.close(code=1011)
        except:
            pass
    except Exception as e:
        logger.error(
            f"Unexpected error in position websocket {position_id}: {e}", 
            exc_info=True
        )
        try:
            await websocket.send_json({"error": f"Internal server error: {str(e)}"})
            await websocket.close(code=1011)  # Internal error
        except:
            pass
    finally:
        # Always cleanup
        position_db.status = "Closed"
        await position_db.save()
        clients.pop(position_id, None)
        logger.info(f"Cleaned up client for position {position_id}")
        