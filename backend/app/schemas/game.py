from pydantic import BaseModel


class GameMetadata(BaseModel):
    id: str
    number: int
    title: str
    description: str
    category: str
    min_players: int
    max_players: int
    modes: list[str]
    scoring: str
    playable_now: bool = True
