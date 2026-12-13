import random
from typing import Any
from app.game_engine.base import BaseGameEngine

DRAW_WORDS = [
    "Lighthouse", "Bicycle", "Campfire", "Telescope", "Waterfall",
    "Backpack", "Guitar", "Submarine", "Treehouse", "Volcano",
]

ACT_PROMPTS = [
    "Brushing your teeth", "Riding a roller coaster", "Baking a cake",
    "Catching a butterfly", "Walking a dog in the rain", "Playing air guitar",
    "Parallel parking", "Building a snowman", "Trying spicy food", "Taking a selfie",
]


class PerformerGuessEngine(BaseGameEngine):
    """Shared engine for Draw & Guess and Act It Out (secret prompt for performer only)."""

    def __init__(self, game_id: str, bank: list[str], max_rounds: int = 10):
        self.game_id = game_id
        self.bank = bank
        self.max_rounds = max_rounds

    def create_initial_state(self, players: list[dict[str, Any]], settings: dict[str, Any]) -> dict[str, Any]:
        words = random.sample(self.bank, k=min(self.max_rounds, len(self.bank)))
        return {
            "game_id": self.game_id,
            "players": players,
            "words": words,
            "current_index": 0,
            "performer_index": 0,
            "strokes": [],
            "guesses": [],
            "solved_by": None,
            "skipped": False,
            "scores": {p["id"]: 0 for p in players},
            "finished": False,
        }

    def validate_action(self, state: dict[str, Any], player_id: str, action: dict[str, Any]) -> tuple[bool, str | None]:
        if state["finished"]:
            return False, "Game is already finished"
        performer_id = state["players"][state["performer_index"]]["id"]
        atype = action.get("type")

        if atype == "draw_stroke":
            if player_id != performer_id:
                return False, "Only the drawer can draw"
            return True, None
        if atype == "clear_canvas":
            if player_id != performer_id:
                return False, "Only the drawer can clear"
            return True, None
        if atype == "skip":
            if player_id != performer_id:
                return False, "Only the active performer can skip"
            return True, None
        if atype == "submit_guess":
            if player_id == performer_id:
                return False, "Performer cannot guess their own prompt"
            if not str(action.get("guess", "")).strip():
                return False, "Guess cannot be empty"
            return True, None
        if atype == "next_round":
            return True, None
        return False, "Invalid action"

    def apply_action(self, state: dict[str, Any], player_id: str, action: dict[str, Any]) -> dict[str, Any]:
        atype = action["type"]
        performer_id = state["players"][state["performer_index"]]["id"]
        target = state["words"][state["current_index"]]

        if atype == "draw_stroke":
            state["strokes"].append(action.get("stroke"))
        elif atype == "clear_canvas":
            state["strokes"] = []
        elif atype == "skip":
            state["skipped"] = True
        elif atype == "submit_guess":
            guess = str(action["guess"]).strip()
            state["guesses"].append({"player_id": player_id, "guess": guess})
            if state["solved_by"] is None and not state["skipped"] and guess.lower() == target.lower():
                state["solved_by"] = player_id
                state["scores"][player_id] = state["scores"].get(player_id, 0) + 2
                state["scores"][performer_id] = state["scores"].get(performer_id, 0) + 1
        elif atype == "next_round":
            if state["current_index"] + 1 >= len(state["words"]):
                state["finished"] = True
            else:
                state["current_index"] += 1
                state["performer_index"] = (state["performer_index"] + 1) % len(state["players"])
                state["strokes"] = []
                state["guesses"] = []
                state["solved_by"] = None
                state["skipped"] = False
        return state

    def get_player_view(self, state: dict[str, Any], player_id: str) -> dict[str, Any]:
        performer = state["players"][state["performer_index"]]
        reveal = state["solved_by"] is not None or state["skipped"] or state["finished"]
        secret = state["words"][state["current_index"]] if (player_id == performer["id"] or reveal) else None
        return {
            "game_id": state["game_id"],
            "current_index": state["current_index"],
            "total_rounds": len(state["words"]),
            "performer_id": performer["id"],
            "performer_name": performer["name"],
            "secret_word": secret,
            "strokes": state["strokes"],
            "guesses": state["guesses"],
            "solved_by": state["solved_by"],
            "skipped": state["skipped"],
            "players": state["players"],
            "scores": state["scores"],
            "finished": state["finished"],
        }

    def check_completion(self, state: dict[str, Any]) -> bool:
        return state["finished"]

    def calculate_results(self, state: dict[str, Any]) -> dict[str, Any]:
        return {"scores": state["scores"]}
