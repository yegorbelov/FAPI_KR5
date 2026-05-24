import os

from fastapi import FastAPI, WebSocket, WebSocketDisconnect

from app.room_manager import room_manager
from app.routers import admin, tasks, users
from app.schemas import HealthResponse, RoomUsersResponse

app = FastAPI(title="FAPI KR5")

app.include_router(tasks.router)
app.include_router(users.router)
app.include_router(admin.router)


@app.get("/health", response_model=HealthResponse)
def health() -> dict:
    return {"status": "ok", "env": os.getenv("APP_ENV", "local")}


@app.get("/rooms/{room_id}/users", response_model=RoomUsersResponse)
def get_room_users(room_id: str) -> dict:
    return {"room_id": room_id, "users": room_manager.get_users(room_id)}


@app.websocket("/ws/rooms/{room_id}")
async def websocket_room(room_id: str, websocket: WebSocket) -> None:
    username = websocket.query_params.get("username")
    if not username or not username.strip():
        await websocket.close(code=1008)
        return

    username = username.strip()
    await websocket.accept()
    room_manager.connect(room_id, username, websocket)

    await room_manager.broadcast(
        room_id,
        {"type": "join", "room_id": room_id, "username": username},
    )

    try:
        while True:
            data = await websocket.receive_json()
            if data.get("type") == "message":
                text = data.get("text", "")
                if len(text) > 300:
                    await websocket.send_json(
                        {"type": "error", "detail": "Message is too long"}
                    )
                    continue
                await room_manager.broadcast(
                    room_id,
                    {
                        "type": "message",
                        "room_id": room_id,
                        "username": username,
                        "text": text,
                    },
                )
    except WebSocketDisconnect:
        room_manager.disconnect(room_id, username, websocket)
        await room_manager.broadcast(
            room_id,
            {"type": "leave", "room_id": room_id, "username": username},
        )
