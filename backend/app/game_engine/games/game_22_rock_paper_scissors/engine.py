from typing import Any
from app.game_engine.base import BaseGameEngine

BEATS = {"rock": "scissors", "scissors": "paper", "paper": "rock"}


class RPSTournamentEngine(BaseGameEngine):
    game_id = "rock-paper-scissors"

    def create_initial_state(self, players: list[dict[str, Any]], settings: dict[str, Any]) -> dict[str, Any]:
        contenders = [p["id"] for p in players]
        return {
            "game_id": self.game_id,
            "players": players,
            "round_contenders": contenders,
            "next_round_winners": [],
            "match_index": 0,
            "choices": {},
            "scores": {p["id"]: 0 for p in players},
            "champion": None,
            "last_result": None,
            "finished": False,
        }

    def _current_pair(self, state: dict[str, Any]) -> tuple[str | None, str | None]:
        c = state["round_contenders"]
        i = state["match_index"] * 2
        if i >= len(c):
            return None, None
        p1 = c[i]
        p2 = c[i + 1] if i + 1 < len(c) else None
        return p1, p2

    def validate_action(self, state: dict[str, Any], player_id: str, action: dict[str, Any]) -> tuple[bool, str | None]:
        if state["finished"]:
            return False, "Tournament is already finished"
        if action.get("type") != "choose":
            return False, "Expected choose"
        p1, p2 = self._current_pair(state)
        if player_id not in (p1, p2):
            return False, "You are not in the active match"
        if player_id in state["choices"]:
            return False, "Choice already locked"
        if str(action.get("choice", "")).lower() not in BEATS:
            return False, "Choice must be rock, paper, or scissors"
        return True, None

    def apply_action(self, state: dict[str, Any], player_id: str, action: dict[str, Any]) -> dict[str, Any]:
        p1, p2 = self._current_pair(state)
        if p2 is None and p1 is not None:
            # Bye advances automatically
            state["next_round_winners"].append(p1)
            self._advance_bracket(state)
            return state

        state["choices"][player_id] = str(action["choice"]).lower()
        if p1 in state["choices"] and p2 in state["choices"]:
            c1, c2 = state["choices"][p1], state["choices"][p2]
            if c1 == c2:
                state["last_result"] = {"tie": True, "choices": {p1: c1, p2: c2}}
                state["choices"] = {}
            else:
                winner = p1 if BEATS[c1] == c2 else p2
                state["scores"][winner] = state["scores"].get(winner, 0) + 1
                state["next_round_winners"].append(winner)
                state["last_result"] = {"tie": False, "winner": winner, "choices": {p1: c1, p2: c2}}
                state["choices"] = {}
                state["match_index"] += 1
                self._advance_bracket(state)
        return state

    def _advance_bracket(self, state: dict[str, Any]) -> None:
        # Handle trailing bye automatically
        c = state["round_contenders"]
        i = state["match_index"] * 2
        if i == len(c) - 1:
            state["next_round_winners"].append(c[i])
            i += 1
        if i >= len(c):
            winners = state["next_round_winners"]
            if len(winners) == 1:
                state["champion"] = winners[0]
                state["finished"] = True
            else:
                state["round_contenders"] = winners
                state["next_round_winners"] = []
                state["match_index"] = 0

    def get_player_view(self, state: dict[str, Any], player_id: str) -> dict[str, Any]:
        p1, p2 = self._current_pair(state)
        return {
            "game_id": state["game_id"],
            "active_match": [p1, p2],
            "my_choice": state["choices"].get(player_id),
            "locked_players": list(state["choices"].keys()),
            "last_result": state["last_result"],
            "champion": state["champion"],
            "players": state["players"],
            "scores": state["scores"],
            "finished": state["finished"],
        }

    def check_completion(self, state: dict[str, Any]) -> bool:
        return state["finished"]

    def calculate_results(self, state: dict[str, Any]) -> dict[str, Any]:
        return {"champion": state["champion"], "scores": state["scores"]}
