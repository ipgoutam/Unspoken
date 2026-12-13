import random
from typing import Any
from app.game_engine.base import BaseGameEngine


class SpeedPuzzleEngine(BaseGameEngine):
    """Reusable engine for puzzles, riddles, emoji detective, word scramble, brain sprint, and co-op clues."""

    def __init__(self, game_id: str, bank: list[dict[str, Any]], max_rounds: int = 10, cooperative: bool = False):
        self.game_id = game_id
        self.bank = bank
        self.max_rounds = max_rounds
        self.cooperative = cooperative

    def create_initial_state(self, players: list[dict[str, Any]], settings: dict[str, Any]) -> dict[str, Any]:
        selected = random.sample(self.bank, k=min(self.max_rounds, len(self.bank)))
        return {
            "game_id": self.game_id,
            "players": players,
            "puzzles": selected,
            "current_index": 0,
            "solved_by": None,
            "scores": {p["id"]: 0 for p in players},
            "team_solved": 0,
            "cooperative": self.cooperative,
            "finished": False,
        }

    def validate_action(self, state: dict[str, Any], player_id: str, action: dict[str, Any]) -> tuple[bool, str | None]:
        if state["finished"]:
            return False, "Game is already finished"
        action_type = action.get("type")
        if action_type not in ("submit_guess", "next_round"):
            return False, "Invalid action"
        if action_type == "submit_guess" and not str(action.get("guess", "")).strip():
            return False, "Guess cannot be empty"
        return True, None

    def apply_action(self, state: dict[str, Any], player_id: str, action: dict[str, Any]) -> dict[str, Any]:
        if action["type"] == "submit_guess":
            puzzle = state["puzzles"][state["current_index"]]
            guess = str(action["guess"]).strip().lower()
            accepted = [a.lower() for a in puzzle.get("accepted", [puzzle.get("answer", "")])]
            if guess in accepted and state["solved_by"] is None:
                state["solved_by"] = player_id
                if self.cooperative:
                    state["team_solved"] += 1
                else:
                    state["scores"][player_id] = state["scores"].get(player_id, 0) + 1
        elif action["type"] == "next_round":
            if state["current_index"] + 1 >= len(state["puzzles"]):
                state["finished"] = True
            else:
                state["current_index"] += 1
                state["solved_by"] = None
        return state

    def get_player_view(self, state: dict[str, Any], player_id: str) -> dict[str, Any]:
        idx = state["current_index"]
        puzzle = None if state["finished"] else state["puzzles"][idx]
        safe_puzzle = None
        if puzzle:
            safe_puzzle = {k: v for k, v in puzzle.items() if k not in ("answer", "accepted")}
            if state["solved_by"] is not None:
                safe_puzzle["answer"] = puzzle.get("answer")
        return {
            "game_id": state["game_id"],
            "current_index": idx,
            "total_rounds": len(state["puzzles"]),
            "current_puzzle": safe_puzzle,
            "solved_by": state["solved_by"],
            "players": state["players"],
            "scores": state["scores"],
            "team_solved": state["team_solved"],
            "cooperative": state["cooperative"],
            "finished": state["finished"],
        }

    def check_completion(self, state: dict[str, Any]) -> bool:
        return state["finished"]

    def calculate_results(self, state: dict[str, Any]) -> dict[str, Any]:
        return {"scores": state["scores"], "team_solved": state["team_solved"], "cooperative": state["cooperative"]}
