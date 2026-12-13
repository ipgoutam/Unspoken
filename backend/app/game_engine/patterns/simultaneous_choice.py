import random
from typing import Any
from app.game_engine.base import BaseGameEngine


class SimultaneousChoiceEngine(BaseGameEngine):
    """Reusable engine for simultaneous private submission + group reveal."""

    def __init__(self, game_id: str, bank: list[dict[str, Any]], max_rounds: int = 10):
        self.game_id = game_id
        self.bank = bank
        self.max_rounds = max_rounds

    def create_initial_state(self, players: list[dict[str, Any]], settings: dict[str, Any]) -> dict[str, Any]:
        selected = random.sample(self.bank, k=min(self.max_rounds, len(self.bank)))
        return {
            "game_id": self.game_id,
            "players": players,
            "prompts": selected,
            "current_index": 0,
            "phase": "answering",
            "submissions": {},
            "history": [],
            "finished": False,
        }

    def validate_action(self, state: dict[str, Any], player_id: str, action: dict[str, Any]) -> tuple[bool, str | None]:
        if state["finished"]:
            return False, "Game is already finished"
        if state["phase"] == "answering":
            if action.get("type") != "submit":
                return False, "Expected submit"
            if player_id in state["submissions"]:
                return False, "Already submitted"
            if not str(action.get("choice", "")).strip():
                return False, "Choice cannot be empty"
            return True, None
        elif state["phase"] == "reveal":
            if action.get("type") != "next_round":
                return False, "Expected next_round"
            return True, None
        return False, "Invalid phase"

    def apply_action(self, state: dict[str, Any], player_id: str, action: dict[str, Any]) -> dict[str, Any]:
        if state["phase"] == "answering":
            state["submissions"][player_id] = str(action["choice"]).strip()
            if len(state["submissions"]) >= len(state["players"]):
                state["history"].append({
                    "prompt": state["prompts"][state["current_index"]],
                    "choices": dict(state["submissions"]),
                })
                state["phase"] = "reveal"
        elif state["phase"] == "reveal":
            if state["current_index"] + 1 >= len(state["prompts"]):
                state["finished"] = True
            else:
                state["current_index"] += 1
                state["submissions"] = {}
                state["phase"] = "answering"
        return state

    def get_player_view(self, state: dict[str, Any], player_id: str) -> dict[str, Any]:
        is_reveal = state["phase"] == "reveal" or state["finished"]
        return {
            "game_id": state["game_id"],
            "current_index": state["current_index"],
            "total_rounds": len(state["prompts"]),
            "current_prompt": None if state["finished"] else state["prompts"][state["current_index"]],
            "phase": state["phase"],
            "players": state["players"],
            "submitted_player_ids": list(state["submissions"].keys()),
            "my_choice": state["submissions"].get(player_id),
            "revealed_choices": state["submissions"] if is_reveal else None,
            "history": state["history"],
            "finished": state["finished"],
        }

    def check_completion(self, state: dict[str, Any]) -> bool:
        return state["finished"]

    def calculate_results(self, state: dict[str, Any]) -> dict[str, Any]:
        return {"history": state["history"], "scoring": "none"}
