from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.database.connection import AsyncSessionLocal
from app.game_engine.catalogue import GAME_CATALOGUE_MAP
from app.game_engine.registry import get_game_engine
from app.models.room import Room, RoomPlayer
from app.websockets.manager import manager

router = APIRouter()

# In-memory authoritative session states keyed by room_code
ACTIVE_SESSIONS: dict[str, dict] = {}


async def _broadcast_player_views(room_code: str, engine, state: dict) -> None:
    for player in state.get("players", []):
        pid = player["id"]
        view = engine.get_player_view(state, pid)
        await manager.send_personal(
            room_code,
            pid,
            {"type": "game.state.updated", "version": 1, "payload": view},
        )


@router.websocket("/ws/rooms/{room_code}/{player_id}")
async def room_websocket(websocket: WebSocket, room_code: str, player_id: str):
    code = room_code.upper()
    await manager.connect(code, player_id, websocket)
    await manager.broadcast_room(
        code,
        {"type": "player.joined", "version": 1, "payload": {"player_id": player_id}},
    )

    if code in ACTIVE_SESSIONS:
        session = ACTIVE_SESSIONS[code]
        engine = get_game_engine(session["game_id"])
        if engine:
            view = engine.get_player_view(session["state"], player_id)
            await manager.send_personal(
                code,
                player_id,
                {"type": "game.state.updated", "version": 1, "payload": view},
            )

    try:
        while True:
            data = await websocket.receive_json()
            event_type = data.get("type", "unknown")
            payload = data.get("payload", {})

            if event_type == "player.ready":
                is_ready = bool(payload.get("is_ready", True))
                async with AsyncSessionLocal() as db:
                    res = await db.execute(select(RoomPlayer).where(RoomPlayer.id == player_id))
                    player_row = res.scalar_one_or_none()
                    if player_row:
                        player_row.is_ready = is_ready
                        await db.commit()
                await manager.broadcast_room(
                    code,
                    {"type": "player.ready.changed", "version": 1, "payload": {"player_id": player_id, "is_ready": is_ready}},
                )

            elif event_type == "game.start":
                async with AsyncSessionLocal() as db:
                    res = await db.execute(
                        select(Room).options(selectinload(Room.players)).where(Room.code == code)
                    )
                    room = res.scalar_one_or_none()
                    if not room:
                        await manager.send_personal(code, player_id, {"type": "error", "version": 1, "payload": {"message": "Room not found"}})
                        continue
                    if room.host_player_id != player_id:
                        await manager.send_personal(code, player_id, {"type": "error", "version": 1, "payload": {"message": "Only host can start"}})
                        continue
                    meta = GAME_CATALOGUE_MAP.get(room.game_id)
                    if meta and len(room.players) < meta.min_players:
                        await manager.send_personal(code, player_id, {"type": "error", "version": 1, "payload": {"message": f"Need at least {meta.min_players} players to start"}})
                        continue
                    engine = get_game_engine(room.game_id)
                    if not engine:
                        await manager.send_personal(code, player_id, {"type": "error", "version": 1, "payload": {"message": "Game engine not available"}})
                        continue
                    players = [{"id": p.id, "name": p.name, "avatar_id": p.avatar_id} for p in room.players]
                    state = engine.create_initial_state(players, room.settings)
                    ACTIVE_SESSIONS[code] = {"game_id": room.game_id, "state": state}
                    await manager.broadcast_room(code, {"type": "game.started", "version": 1, "payload": {"game_id": room.game_id}})
                    await _broadcast_player_views(code, engine, state)

            elif event_type == "game.action":
                session = ACTIVE_SESSIONS.get(code)
                if not session:
                    await manager.send_personal(code, player_id, {"type": "error", "version": 1, "payload": {"message": "No active game"}})
                    continue
                engine = get_game_engine(session["game_id"])
                if not engine:
                    continue
                ok, err = engine.validate_action(session["state"], player_id, payload)
                if not ok:
                    await manager.send_personal(code, player_id, {"type": "error", "version": 1, "payload": {"message": err or "Invalid action"}})
                    continue
                session["state"] = engine.apply_action(session["state"], player_id, payload)
                await _broadcast_player_views(code, engine, session["state"])
                if engine.check_completion(session["state"]):
                    results = engine.calculate_results(session["state"])
                    await manager.broadcast_room(code, {"type": "game.finished", "version": 1, "payload": results})

            else:
                await manager.broadcast_room(
                    code,
                    {"type": event_type, "version": 1, "payload": payload},
                )
    except WebSocketDisconnect:
        manager.disconnect(code, player_id)
        await manager.broadcast_room(
            code,
            {"type": "player.left", "version": 1, "payload": {"player_id": player_id}},
        )
