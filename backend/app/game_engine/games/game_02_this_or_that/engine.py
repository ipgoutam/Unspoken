import random
from typing import Any
from app.game_engine.base import BaseGameEngine

THIS_OR_THAT_BANK = [
    {"id": "tot1", "category": "Lifestyle", "option_a": "Early morning", "option_b": "Late night"},
    {"id": "tot2", "category": "Travel", "option_a": "Mountains", "option_b": "Beach"},
    {"id": "tot3", "category": "Food", "option_a": "Sweet breakfast", "option_b": "Savoury breakfast"},
    {"id": "tot4", "category": "Entertainment", "option_a": "Read the book", "option_b": "Watch the movie"},
    {"id": "tot5", "category": "Friendship", "option_a": "Small dinner", "option_b": "Big party"},
    {"id": "tot6", "category": "Personality", "option_a": "Plan every detail", "option_b": "Go with the flow"},
    {"id": "tot7", "category": "Food", "option_a": "Coffee", "option_b": "Tea"},
    {"id": "tot8", "category": "Travel", "option_a": "Window seat", "option_b": "Aisle seat"},
    {"id": "tot9", "category": "Lifestyle", "option_a": "Cook at home", "option_b": "Order takeout"},
    {"id": "tot10", "category": "Deep", "option_a": "Know the future", "option_b": "Change the past"},
]


class ThisOrThatEngine(BaseGameEngine):
    game_id = "this-or-that"

    def create_initial_state(self, players: list[dict[str, Any]], settings: dict[str, Any]) -> dict[str, Any]:
        selected = random.sample(THIS_OR_THAT_BANK, k=min(10, len(THIS_OR_THAT_BANK)))
        return {
            "game_id": self.game_id,
            "players": players,
            "questions": selected,
            "current_index": 0,
            "phase": "answering",
            "submissions": {},
            "history": [],
            "finished": False,
        }

    def validate_action(self, state: dict[str, Any], player_id: str, action: dict[str, Any]) -> tuple[bool, str | None]:
        if state["finished"]:
            return False, "Game is already finished"
        action_type = action.get("type")
        if state["phase"] == "answering":
            if action_type != "submit_choice":
                return False, "Expected submit_choice"
            if player_id in state["submissions"]:
                return False, "Already submitted for this round"
            if action.get("choice") not in ("A", "B"):
                return False, "Choice must be A or B"
            return True, None
        elif state["phase"] == "reveal":
            if action_type != "next_round":
                return False, "Expected next_round"
            return True, None
        return False, "Invalid phase"

    def apply_action(self, state: dict[str, Any], player_id: str, action: dict[str, Any]) -> dict[str, Any]:
        if state["phase"] == "answering":
            state["submissions"][player_id] = action["choice"]
            if len(state["submissions"]) >= len(state["players"]):
                q = state["questions"][state["current_index"]]
                state["history"].append({
                    "question": q,
                    "choices": dict(state["submissions"]),
                })
                state["phase"] = "reveal"
        elif state["phase"] == "reveal":
            if state["current_index"] + 1 >= len(state["questions"]):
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
            "total_questions": len(state["questions"]),
            "current_question": None if state["finished"] else state["questions"][state["current_index"]],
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
