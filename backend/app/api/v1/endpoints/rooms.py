import random
import string
import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database.dependencies import get_db
from app.game_engine.catalogue import GAME_CATALOGUE_MAP
from app.models.room import Room, RoomPlayer
from app.schemas.room import CreateRoomRequest, JoinRoomRequest, RoomPlayerResponse, RoomResponse

router = APIRouter()


def _generate_room_code() -> str:
    chars = string.ascii_uppercase + string.digits
    return "".join(random.choices(chars, k=6))


def _serialize_room(room: Room, player_id: str | None = None) -> RoomResponse:
    return RoomResponse(
        id=room.id,
        code=room.code,
        game_id=room.game_id,
        host_player_id=room.host_player_id,
        status=room.status,
        settings=room.settings,
        players=[
            RoomPlayerResponse(
                id=p.id,
                name=p.name,
                avatar_id=p.avatar_id,
                seat_order=p.seat_order,
                is_ready=p.is_ready,
                is_connected=p.is_connected,
            )
            for p in room.players
        ],
        player_id=player_id,
    )


@router.post("", response_model=RoomResponse, status_code=status.HTTP_201_CREATED)
async def create_room(payload: CreateRoomRequest, db: AsyncSession = Depends(get_db)):
    if payload.game_id not in GAME_CATALOGUE_MAP:
        raise HTTPException(status_code=404, detail="Game not found")

    host_id = str(uuid.uuid4())
    code = _generate_room_code()
    room = Room(
        code=code,
        game_id=payload.game_id,
        host_player_id=host_id,
        status="lobby",
        settings=payload.settings,
    )
    host_player = RoomPlayer(
        id=host_id,
        name=payload.host_name.strip(),
        avatar_id=payload.avatar_id,
        seat_order=0,
        is_ready=True,
        is_connected=True,
    )
    room.players.append(host_player)
    db.add(room)
    await db.commit()
    await db.refresh(room, ["players"])
    return _serialize_room(room, player_id=host_id)


@router.get("/{code}", response_model=RoomResponse)
async def get_room(code: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Room).options(selectinload(Room.players)).where(Room.code == code.upper())
    )
    room = result.scalar_one_or_none()
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    return _serialize_room(room)


@router.post("/{code}/join", response_model=RoomResponse)
async def join_room(code: str, payload: JoinRoomRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Room).options(selectinload(Room.players)).where(Room.code == code.upper())
    )
    room = result.scalar_one_or_none()
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")

    game = GAME_CATALOGUE_MAP.get(room.game_id)
    if game and len(room.players) >= game.max_players:
        raise HTTPException(status_code=400, detail="Room is full")

    player = RoomPlayer(
        id=str(uuid.uuid4()),
        room_id=room.id,
        name=payload.player_name.strip(),
        avatar_id=payload.avatar_id,
        seat_order=len(room.players),
        is_ready=False,
        is_connected=True,
    )
    db.add(player)
    await db.commit()
    await db.refresh(room, ["players"])
    return _serialize_room(room, player_id=player.id)
