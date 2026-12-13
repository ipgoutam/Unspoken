import time
from typing import Any
from app.game_engine.base import BaseGameEngine


class ReactionRaceEngine(BaseGameEngine):
    game_id = "reaction-race"

    def create_initial_state(self, players: list[dict[str, Any]], settings: dict[str, Any]) -> dict[str, Any]:
        return {
            "game_id": self.game_id,
            "players": players,
            "current_index": 0,
            "total_rounds": 10,
            "phase": "waiting",
            "signal_ts": None,
            "reactions": {},
            "false_starts": [],
            "scores": {p["id"]: 0 for p in players},
            "finished": False,
        }

    def validate_action(self, state: dict[str, Any], player_id: str, action: dict[str, Any]) -> tuple[bool, str | None]:
        if state["finished"]:
            return False, "Game is already finished"
        atype = action.get("type")
        if atype not in ("trigger_signal", "react", "next_round"):
            return False, "Invalid action"
        if atype == "react" and player_id in state["reactions"]:
            return False, "Already reacted this round"
        return True, None

    def apply_action(self, state: dict[str, Any], player_id: str, action: dict[str, Any]) -> dict[str, Any]:
        atype = action["type"]
        if atype == "trigger_signal" and state["phase"] == "waiting":
            state["phase"] = "signal"
            state["signal_ts"] = time.monotonic()
        elif atype == "react":
            if state["phase"] == "waiting":
                state["false_starts"].append(player_id)
                state["reactions"][player_id] = -1
                state["scores"][player_id] = state["scores"].get(player_id, 0) - 1
            elif state["phase"] == "signal":
                ms = int((time.monotonic() - (state["signal_ts"] or time.monotonic())) * 1000)
                state["reactions"][player_id] = max(1, ms)
                rank = sum(1 for v in state["reactions"].values() if v > 0)
                pts = max(1, 4 - rank)
                state["scores"][player_id] = state["scores"].get(player_id, 0) + pts
            if len(state["reactions"]) >= len(state["players"]):
                state["phase"] = "reveal"
        elif atype == "next_round":
            if state["current_index"] + 1 >= state["total_rounds"]:
                state["finished"] = True
            else:
                state["current_index"] += 1
                state["phase"] = "waiting"
                state["signal_ts"] = None
                state["reactions"] = {}
                state["false_starts"] = []
        return state

    def get_player_view(self, state: dict[str, Any], player_id: str) -> dict[str, Any]:
        return {
            "game_id": state["game_id"],
            "current_index": state["current_index"],
            "total_rounds": state["total_rounds"],
            "phase": state["phase"],
            "reactions": state["reactions"] if state["phase"] == "reveal" else None,
            "false_starts": state["false_starts"],
            "players": state["players"],
            "scores": state["scores"],
            "finished": state["finished"],
        }

    def check_completion(self, state: dict[str, Any]) -> bool:
        return state["finished"]

    def calculate_results(self, state: dict[str, Any]) -> dict[str, Any]:
        return {"scores": state["scores"]}
