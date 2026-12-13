from abc import ABC, abstractmethod
from typing import Any


class BaseGameEngine(ABC):
    game_id: str

    @abstractmethod
    def create_initial_state(self, players: list[dict[str, Any]], settings: dict[str, Any]) -> dict[str, Any]:
        """Create the initial authoritative game state."""

    @abstractmethod
    def validate_action(self, state: dict[str, Any], player_id: str, action: dict[str, Any]) -> tuple[bool, str | None]:
        """Validate whether player_id can perform action in the current state."""

    @abstractmethod
    def apply_action(self, state: dict[str, Any], player_id: str, action: dict[str, Any]) -> dict[str, Any]:
        """Apply a validated action and return the updated state."""

    @abstractmethod
    def get_player_view(self, state: dict[str, Any], player_id: str) -> dict[str, Any]:
        """Return a sanitized state view for a specific player (hiding private info)."""

    @abstractmethod
    def check_completion(self, state: dict[str, Any]) -> bool:
        """Return True if the game session has finished."""

    @abstractmethod
    def calculate_results(self, state: dict[str, Any]) -> dict[str, Any]:
        """Return final recap/leaderboard data."""
