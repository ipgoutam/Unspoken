from collections import defaultdict
from fastapi import WebSocket


class ConnectionManager:
    def __init__(self) -> None:
        self.rooms: dict[str, dict[str, WebSocket]] = defaultdict(dict)

    async def connect(self, room_code: str, player_id: str, websocket: WebSocket) -> None:
        await websocket.accept()
        self.rooms[room_code][player_id] = websocket

    def disconnect(self, room_code: str, player_id: str) -> None:
        if room_code in self.rooms and player_id in self.rooms[room_code]:
            del self.rooms[room_code][player_id]
            if not self.rooms[room_code]:
                del self.rooms[room_code]

    async def send_personal(self, room_code: str, player_id: str, event: dict) -> None:
        ws = self.rooms.get(room_code, {}).get(player_id)
        if ws:
            await ws.send_json(event)

    async def broadcast_room(self, room_code: str, event: dict) -> None:
        for ws in list(self.rooms.get(room_code, {}).values()):
            await ws.send_json(event)


manager = ConnectionManager()
