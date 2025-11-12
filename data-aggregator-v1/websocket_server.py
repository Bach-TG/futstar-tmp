import uvicorn
from calculate_realtime import realtime_momentum_loop
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse

app = FastAPI()
clients = set()


@app.websocket("/ws/momentum")
async def websocket_momentum(ws: WebSocket):
    await ws.accept()
    clients.add(ws)
    print("[WebSocket] ✅ Client connected.")

    try:
        async for data in realtime_momentum_loop():
            # broadcast tới tất cả client
            await broadcast(data)
    except WebSocketDisconnect:
        clients.remove(ws)
        print("[WebSocket] ❌ Client disconnected.")
    except Exception as e:
        print(f"[WebSocket] ⚠️ Error: {e}")


async def broadcast(data: dict):
    """Gửi dữ liệu tới tất cả client còn sống."""
    living = set()
    for ws in clients:
        try:
            await ws.send_json(data)
            living.add(ws)
        except Exception:
            continue
    clients.clear()
    clients.update(living)


@app.get("/", response_class=HTMLResponse)
async def root_page():
    """Giao diện UI hiển thị dữ liệu live."""
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Momentum Live</title>
        <style>
            body { font-family: Arial; background: #0d1117; color: #e6edf3; padding: 2em; }
            h1 { color: #58a6ff; }
            .momentum { font-size: 1.3em; margin-top: 1.5em; }
            .value { color: #ffd700; font-weight: bold; }
        </style>
    </head>
    <body>
        <h1>⚽ Live Momentum Dashboard</h1>
        <div class="momentum">
            ⏱️ Time: <span class="value" id="time">--</span><br/>
            🏠 Home Threat: <span class="value" id="home">--</span><br/>
            🛡️ Away Threat: <span class="value" id="away">--</span><br/>
            📊 Momentum Index: <span class="value" id="momentum">--</span>
        </div>

        <script>
            const ws = new WebSocket("ws://" + location.host + "/ws/momentum");
            ws.onmessage = (event) => {
                const data = JSON.parse(event.data);
                document.getElementById("time").textContent = data.time;
                document.getElementById("home").textContent = data.home_threat;
                document.getElementById("away").textContent = data.away_threat;
                document.getElementById("momentum").textContent = data.momentum_index + "%";
            };
            ws.onopen = () => console.log("✅ Connected to WebSocket");
            ws.onclose = () => console.log("❌ WebSocket closed");
        </script>
    </body>
    </html>
    """


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8088)
