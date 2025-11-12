import asyncio
import json

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, WebSocketException

router = APIRouter(tags=["websockets"])

clients: dict[str, WebSocket] = {}





@router.websocket("/{match_id}/ws")
async def websocket_endpoint(websocket: WebSocket, match_id: str):
    await websocket.accept()
    with open("momentum_index_filled.json", "r") as f:
        sample_data = json.load(f)
    clients[match_id] = websocket
    try:
        for item in sample_data:
            await websocket.send_json(str(item))
            await asyncio.sleep(1)
    except WebSocketDisconnect:
        clients.pop(match_id, None)
    except WebSocketException as e:
        clients.pop(match_id, None)
        await websocket.close(code=e.code)
    