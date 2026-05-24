from fastapi import WebSocket


class RoomManager:
    def __init__(self) -> None:
        self._rooms: dict[str, dict[str, list[WebSocket]]] = {}

    def connect(self, room_id: str, username: str, websocket: WebSocket) -> None:
        if room_id not in self._rooms:
            self._rooms[room_id] = {}
        if username not in self._rooms[room_id]:
            self._rooms[room_id][username] = []
        self._rooms[room_id][username].append(websocket)

    def disconnect(self, room_id: str, username: str, websocket: WebSocket) -> None:
        room = self._rooms.get(room_id)
        if room is None:
            return
        connections = room.get(username)
        if connections is None:
            return
        if websocket in connections:
            connections.remove(websocket)
        if not connections:
            room.pop(username, None)
        if not room:
            self._rooms.pop(room_id, None)

    async def broadcast(self, room_id: str, payload: dict) -> None:
        room = self._rooms.get(room_id, {})
        for connections in room.values():
            for websocket in connections:
                await websocket.send_json(payload)

    def get_users(self, room_id: str) -> list[str]:
        room = self._rooms.get(room_id, {})
        return sorted(room.keys())

    def clear(self) -> None:
        self._rooms.clear()


room_manager = RoomManager()
