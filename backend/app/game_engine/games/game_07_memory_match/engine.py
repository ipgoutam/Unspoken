import random
from typing import Any
from app.game_engine.base import BaseGameEngine

SYMBOLS = ["leaf", "sun", "moon", "wind", "flame", "compass", "feather", "anchor"]


class MemoryMatchEngine(BaseGameEngine):
    game_id = "memory-match"

    def create_initial_state(self, players: list[dict[str, Any]], settings: dict[str, Any]) -> dict[str, Any]:
        pair_count = min(max(int(settings.get("pairs", 8)), 4), len(SYMBOLS))
        chosen = SYMBOLS[:pair_count]
        deck = chosen * 2
        random.shuffle(deck)
        cards = [{"index": i, "symbol": sym, "matched": False} for i, sym in enumerate(deck)]
        return {
            "game_id": self.game_id,
            "players": players,
            "cards": cards,
            "flipped_indices": [],
            "active_player_index": 0,
            "scores": {p["id"]: 0 for p in players},
            "last_mismatch": [],
            "finished": False,
        }

    def validate_action(self, state: dict[str, Any], player_id: str, action: dict[str, Any]) -> tuple[bool, str | None]:
        if state["finished"]:
            return False, "Game is already finished"
        active_id = state["players"][state["active_player_index"]]["id"]
        if player_id != active_id:
            return False, "It is not your turn"
        if action.get("type") != "flip_card":
            return False, "Invalid action type"
        idx = action.get("index")
        if not isinstance(idx, int) or idx < 0 or idx >= len(state["cards"]):
            return False, "Invalid card index"
        if state["cards"][idx]["matched"]:
            return False, "Card already matched"
        if idx in state["flipped_indices"]:
            return False, "Cannot flip the same card twice in one turn"
        return True, None

    def apply_action(self, state: dict[str, Any], player_id: str, action: dict[str, Any]) -> dict[str, Any]:
        state["last_mismatch"] = []
        idx = action["index"]
        state["flipped_indices"].append(idx)

        if len(state["flipped_indices"]) == 2:
            i1, i2 = state["flipped_indices"]
            c1, c2 = state["cards"][i1], state["cards"][i2]
            if c1["symbol"] == c2["symbol"]:
                c1["matched"] = True
                c2["matched"] = True
                state["scores"][player_id] = state["scores"].get(player_id, 0) + 1
                state["flipped_indices"] = []
                if all(c["matched"] for c in state["cards"]):
                    state["finished"] = True
            else:
                state["last_mismatch"] = [
                    {"index": i1, "symbol": c1["symbol"]},
                    {"index": i2, "symbol": c2["symbol"]},
                ]
                state["flipped_indices"] = []
                state["active_player_index"] = (state["active_player_index"] + 1) % len(state["players"])
        return state

    def get_player_view(self, state: dict[str, Any], player_id: str) -> dict[str, Any]:
        visible_cards = []
        for c in state["cards"]:
            revealed = c["matched"] or c["index"] in state["flipped_indices"]
            visible_cards.append({
                "index": c["index"],
                "matched": c["matched"],
                "symbol": c["symbol"] if revealed else None,
            })
        return {
            "game_id": state["game_id"],
            "cards": visible_cards,
            "flipped_indices": state["flipped_indices"],
            "last_mismatch": state["last_mismatch"],
            "active_player_id": state["players"][state["active_player_index"]]["id"],
            "players": state["players"],
            "scores": state["scores"],
            "finished": state["finished"],
        }

    def check_completion(self, state: dict[str, Any]) -> bool:
        return state["finished"]

    def calculate_results(self, state: dict[str, Any]) -> dict[str, Any]:
        return {"scores": state["scores"]}
