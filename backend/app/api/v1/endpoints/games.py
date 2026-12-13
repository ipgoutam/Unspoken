from fastapi import APIRouter, HTTPException
from app.game_engine.catalogue import GAME_CATALOGUE, GAME_CATALOGUE_MAP
from app.schemas.game import GameMetadata

router = APIRouter()


@router.get("", response_model=list[GameMetadata])
async def list_games(category: str | None = None):
    if category:
        return [g for g in GAME_CATALOGUE if g.category.lower() == category.lower()]
    return GAME_CATALOGUE


@router.get("/{game_id}", response_model=GameMetadata)
async def get_game(game_id: str):
    game = GAME_CATALOGUE_MAP.get(game_id)
    if not game:
        raise HTTPException(status_code=404, detail="Game not found")
    return game
