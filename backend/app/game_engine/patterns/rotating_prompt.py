import random
from typing import Any
from app.game_engine.base import BaseGameEngine


class RotatingPromptEngine(BaseGameEngine):
    """Reusable engine for rotating-turn prompt/activity games."""

    def __init__(self, game_id: str, bank: list[dict[str, Any]], max_rounds: int = 10, no_repeat_words: bool = False):
        self.game_id = game_id
        self.bank = bank
        self.max_rounds = max_rounds
        self.no_repeat_words = no_repeat_words

    def create_initial_state(self, players: list[dict[str, Any]], settings: dict[str, Any]) -> dict[str, Any]:
        selected = random.sample(self.bank, k=min(self.max_rounds, len(self.bank)))
        return {
            "game_id": self.game_id,
            "players": players,
            "prompts": selected,
            "current_index": 0,
            "active_player_index": 0,
            "entries": [],
            "used_words": [],
            "scores": {p["id"]: 0 for p in players},
            "finished": False,
        }

    def validate_action(self, state: dict[str, Any], player_id: str, action: dict[str, Any]) -> tuple[bool, str | None]:
        if state["finished"]:
            return False, "Game is already finished"
        active_player = state["players"][state["active_player_index"]]
        if active_player["id"] != player_id:
            return False, "It is not your turn"
        action_type = action.get("type")
        if action_type not in ("submit", "skip", "end_story"):
            return False, "Invalid action type"
        if action_type == "submit":
            text = str(action.get("text", "")).strip()
            if not text:
                return False, "Response cannot be empty"
            if self.no_repeat_words and text.lower() in state["used_words"]:
                return False, "Word already used in this session"
        return True, None

    def apply_action(self, state: dict[str, Any], player_id: str, action: dict[str, Any]) -> dict[str, Any]:
        if action["type"] == "end_story":
            state["finished"] = True
            return state

        idx = state["current_index"]
        prompt = state["prompts"][idx] if idx < len(state["prompts"]) else {"text": "Continue"}
        active_player = state["players"][state["active_player_index"]]
        text = None if action["type"] == "skip" else str(action.get("text", "")).strip()

        if text and self.no_repeat_words:
            state["used_words"].append(text.lower())
            state["scores"][player_id] = state["scores"].get(player_id, 0) + 1

        state["entries"].append({
            "round": idx + 1,
            "prompt": prompt.get("text", ""),
            "player_id": player_id,
            "player_name": active_player["name"],
            "text": text,
            "skipped": action["type"] == "skip",
        })

        if idx + 1 >= len(state["prompts"]):
            state["finished"] = True
        else:
            state["current_index"] = idx + 1
            state["active_player_index"] = (state["active_player_index"] + 1) % len(state["players"])
        return state

    def get_player_view(self, state: dict[str, Any], player_id: str) -> dict[str, Any]:
        idx = state["current_index"]
        return {
            "game_id": state["game_id"],
            "current_index": idx,
            "total_rounds": len(state["prompts"]),
            "current_prompt": None if state["finished"] else state["prompts"][idx],
            "active_player_id": state["players"][state["active_player_index"]]["id"],
            "players": state["players"],
            "entries": state["entries"],
            "scores": state["scores"],
            "finished": state["finished"],
        }

    def check_completion(self, state: dict[str, Any]) -> bool:
        return state["finished"]

    def calculate_results(self, state: dict[str, Any]) -> dict[str, Any]:
        return {"entries": state["entries"], "scores": state["scores"]}
