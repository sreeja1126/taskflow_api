from fastapi import APIRouter, WebSocket, WebSocketDisconnect

router = APIRouter()

# This manager handles all active users connected to the live feed
class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        # Pushes a JSON update to every connected screen instantly
        for connection in self.active_connections:
            await connection.send_json(message)

manager = ConnectionManager()

@router.websocket("/ws/tasks")
async def task_websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            # Keeps the line open and listens for pings
            data = await websocket.receive_text()
            await websocket.send_text(f"Connection active. You said: {data}")
    except WebSocketDisconnect:
        manager.disconnect(websocket)