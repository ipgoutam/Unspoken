from pydantic import BaseModel, Field


class CreateRoomRequest(BaseModel):
    game_id: str
    host_name: str = Field(min_length=1, max_length=60)
    avatar_id: str = "leaf"
    settings: dict = Field(default_factory=dict)


class JoinRoomRequest(BaseModel):
    player_name: str = Field(min_length=1, max_length=60)
    avatar_id: str = "leaf"


class RoomPlayerResponse(BaseModel):
    id: str
    name: str
    avatar_id: str
    seat_order: int
    is_ready: bool
    is_connected: bool


class RoomResponse(BaseModel):
    id: str
    code: str
    game_id: str
    host_player_id: str
    status: str
    settings: dict
    players: list[RoomPlayerResponse]
    player_id: str | None = None
