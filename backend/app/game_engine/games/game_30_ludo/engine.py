import random
from typing import Any
from app.game_engine.base import BaseGameEngine

SAFE_SQUARES = {0, 8, 13, 21, 26, 34, 39, 47}
BOARD_LEN = 52
HOME_GOAL = 57


class LudoEngine(BaseGameEngine):
    game_id = "ludo"

    def create_initial_state(self, players: list[dict[str, Any]], settings: dict[str, Any]) -> dict[str, Any]:
        team_mode = bool(settings.get("team_mode", False))
        # Relative progress per token: -1 (yard), 0..50 (main track steps), 51..56 (home column), 57 (home)
        tokens = {p["id"]: [-1, -1, -1, -1] for p in players}
        offsets = {p["id"]: (i * (BOARD_LEN // max(2, len(players)))) % BOARD_LEN for i, p in enumerate(players)}
        return {
            "game_id": self.game_id,
            "players": players,
            "team_mode": team_mode,
            "tokens": tokens,
            "offsets": offsets,
            "turn_index": 0,
            "dice_value": None,
            "winner": None,
            "finished": False,
        }

    def _abs_pos(self, state: dict[str, Any], pid: str, rel: int) -> int | None:
        if rel < 0 or rel > 50:
            return None
        return (state["offsets"][pid] + rel) % BOARD_LEN

    def _legal_tokens(self, state: dict[str, Any], pid: str, roll: int) -> list[int]:
        legal = []
        for idx, pos in enumerate(state["tokens"][pid]):
            if pos == -1 and roll == 6:
                legal.append(idx)
            elif 0 <= pos and pos + roll <= HOME_GOAL:
                legal.append(idx)
        return legal

    def validate_action(self, state: dict[str, Any], player_id: str, action: dict[str, Any]) -> tuple[bool, str | None]:
        if state["finished"]:
            return False, "Game is already finished"
        active_id = state["players"][state["turn_index"]]["id"]
        if player_id != active_id:
            return False, "It is not your turn"

        atype = action.get("type")
        if atype == "roll_dice":
            if state["dice_value"] is not None:
                return False, "Dice already rolled; move a token"
            return True, None

        if atype == "move_token":
            if state["dice_value"] is None:
                return False, "Roll the dice first"
            t_idx = action.get("token_index")
            if t_idx not in self._legal_tokens(state, player_id, state["dice_value"]):
                return False, "Illegal token move"
            return True, None

        return False, "Invalid action"

    def apply_action(self, state: dict[str, Any], player_id: str, action: dict[str, Any]) -> dict[str, Any]:
        atype = action["type"]
        if atype == "roll_dice":
            roll = random.randint(1, 6)
            state["dice_value"] = roll
            if not self._legal_tokens(state, player_id, roll):
                # No legal move -> pass turn
                state["dice_value"] = None
                state["turn_index"] = (state["turn_index"] + 1) % len(state["players"])
            return state

        if atype == "move_token":
            roll = state["dice_value"]
            t_idx = action["token_index"]
            pos = state["tokens"][player_id][t_idx]
            new_pos = 0 if pos == -1 else pos + roll
            state["tokens"][player_id][t_idx] = new_pos

            captured = False
            abs_sq = self._abs_pos(state, player_id, new_pos)
            if abs_sq is not None and abs_sq not in SAFE_SQUARES:
                for other_pid, other_tokens in state["tokens"].items():
                    if other_pid == player_id:
                        continue
                    # Check blockade (2+ opponent tokens on square)
                    matching = [oi for oi, orel in enumerate(other_tokens) if self._abs_pos(state, other_pid, orel) == abs_sq]
                    if len(matching) == 1:
                        other_tokens[matching[0]] = -1
                        captured = True

            state["dice_value"] = None
            if all(p == HOME_GOAL for p in state["tokens"][player_id]):
                state["winner"] = player_id
                state["finished"] = True
                return state

            if roll != 6 and not captured:
                state["turn_index"] = (state["turn_index"] + 1) % len(state["players"])
        return state

    def get_player_view(self, state: dict[str, Any], player_id: str) -> dict[str, Any]:
        active_id = state["players"][state["turn_index"]]["id"]
        legal = self._legal_tokens(state, player_id, state["dice_value"]) if (state["dice_value"] and player_id == active_id) else []
        return {
            "game_id": state["game_id"],
            "active_player_id": active_id,
            "dice_value": state["dice_value"],
            "legal_tokens": legal,
            "tokens": state["tokens"],
            "offsets": state["offsets"],
            "winner": state["winner"],
            "players": state["players"],
            "finished": state["finished"],
        }

    def check_completion(self, state: dict[str, Any]) -> bool:
        return state["finished"]

    def calculate_results(self, state: dict[str, Any]) -> dict[str, Any]:
        return {"winner": state["winner"]}
