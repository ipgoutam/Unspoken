from typing import Any
from app.game_engine.base import BaseGameEngine

DIFFERENCE_SETS = [
    {
        "title": "Park Bench Scene",
        "differences": [
            {"id": "d1", "label": "Missing bird on bench", "x": 0.25, "y": 0.35, "radius": 0.08},
            {"id": "d2", "label": "Extra cloud", "x": 0.72, "y": 0.18, "radius": 0.08},
            {"id": "d3", "label": "Lamp post colour", "x": 0.50, "y": 0.45, "radius": 0.08},
            {"id": "d4", "label": "Flower pot moved", "x": 0.18, "y": 0.78, "radius": 0.08},
            {"id": "d5", "label": "Clock hand angle", "x": 0.82, "y": 0.65, "radius": 0.08},
        ],
    },
    {
        "title": "Cafe Table Scene",
        "differences": [
            {"id": "d1", "label": "Spoon missing", "x": 0.30, "y": 0.60, "radius": 0.08},
            {"id": "d2", "label": "Book open vs closed", "x": 0.65, "y": 0.55, "radius": 0.08},
            {"id": "d3", "label": "Window curtain", "x": 0.20, "y": 0.22, "radius": 0.08},
            {"id": "d4", "label": "Coffee steam", "x": 0.45, "y": 0.40, "radius": 0.08},
            {"id": "d5", "label": "Wall frame tilted", "x": 0.78, "y": 0.25, "radius": 0.08},
        ],
    },
]


class SpotTheDifferenceEngine(BaseGameEngine):
    game_id = "spot-the-difference"

    def create_initial_state(self, players: list[dict[str, Any]], settings: dict[str, Any]) -> dict[str, Any]:
        return {
            "game_id": self.game_id,
            "players": players,
            "sets": DIFFERENCE_SETS,
            "current_index": 0,
            "found_ids": [],
            "scores": {p["id"]: 0 for p in players},
            "finished": False,
        }

    def validate_action(self, state: dict[str, Any], player_id: str, action: dict[str, Any]) -> tuple[bool, str | None]:
        if state["finished"]:
            return False, "Game is already finished"
        atype = action.get("type")
        if atype not in ("tap_point", "next_round"):
            return False, "Invalid action"
        if atype == "tap_point":
            x, y = action.get("x"), action.get("y")
            if not isinstance(x, (int, float)) or not isinstance(y, (int, float)):
                return False, "Coordinates x and y must be numeric"
            if not (0 <= x <= 1 and 0 <= y <= 1):
                return False, "Coordinates must be normalized between 0 and 1"
        return True, None

    def apply_action(self, state: dict[str, Any], player_id: str, action: dict[str, Any]) -> dict[str, Any]:
        if action["type"] == "tap_point":
            x, y = action["x"], action["y"]
            diffs = state["sets"][state["current_index"]]["differences"]
            for d in diffs:
                if d["id"] in state["found_ids"]:
                    continue
                dist_sq = (x - d["x"]) ** 2 + (y - d["y"]) ** 2
                if dist_sq <= d["radius"] ** 2:
                    state["found_ids"].append(d["id"])
                    state["scores"][player_id] = state["scores"].get(player_id, 0) + 1
                    break
        elif action["type"] == "next_round":
            if state["current_index"] + 1 >= len(state["sets"]):
                state["finished"] = True
            else:
                state["current_index"] += 1
                state["found_ids"] = []
        return state

    def get_player_view(self, state: dict[str, Any], player_id: str) -> dict[str, Any]:
        cur = None if state["finished"] else state["sets"][state["current_index"]]
        found_items = []
        if cur:
            found_items = [d for d in cur["differences"] if d["id"] in state["found_ids"]]
        return {
            "game_id": state["game_id"],
            "current_index": state["current_index"],
            "total_rounds": len(state["sets"]),
            "title": cur["title"] if cur else None,
            "found_differences": found_items,
            "total_differences": 5,
            "players": state["players"],
            "scores": state["scores"],
            "finished": state["finished"],
        }

    def check_completion(self, state: dict[str, Any]) -> bool:
        return state["finished"]

    def calculate_results(self, state: dict[str, Any]) -> dict[str, Any]:
        return {"scores": state["scores"]}
