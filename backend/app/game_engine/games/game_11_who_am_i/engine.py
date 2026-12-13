import random
from typing import Any
from app.game_engine.base import BaseGameEngine

IDENTITIES = [
    "Albert Einstein", "Sherlock Holmes", "Cleopatra", "Amelia Earhart",
    "Spider-Man", "Leonardo da Vinci", "Taylor Swift", "Yoda", "Neil Armstrong", "Marie Curie",
]


class WhoAmIEngine(BaseGameEngine):
    game_id = "who-am-i"

    def create_initial_state(self, players: list[dict[str, Any]], settings: dict[str, Any]) -> dict[str, Any]:
        pool = random.sample(IDENTITIES, k=len(players))
        identities = {p["id"]: pool[i] for i, p in enumerate(players)}
        return {
            "game_id": self.game_id,
            "players": players,
            "identities": identities,
            "guessed": {p["id"]: False for p in players},
            "active_player_index": 0,
            "questions": [],
            "scores": {p["id"]: 0 for p in players},
            "question_count": {p["id"]: 0 for p in players},
            "finished": False,
        }

    def validate_action(self, state: dict[str, Any], player_id: str, action: dict[str, Any]) -> tuple[bool, str | None]:
        if state["finished"]:
            return False, "Game is already finished"
        active_id = state["players"][state["active_player_index"]]["id"]
        atype = action.get("type")
        if atype == "ask_question":
            if player_id != active_id:
                return False, "Only the active player can ask"
            if not str(action.get("question", "")).strip():
                return False, "Question cannot be empty"
            return True, None
        if atype == "answer_question":
            if player_id == active_id:
                return False, "Cannot answer your own question"
            return True, None
        if atype == "guess_identity":
            if player_id != active_id:
                return False, "Not your turn"
            if not str(action.get("guess", "")).strip():
                return False, "Guess cannot be empty"
            return True, None
        if atype == "end_turn":
            if player_id != active_id:
                return False, "Not your turn"
            return True, None
        return False, "Invalid action"

    def _advance_turn(self, state: dict[str, Any]) -> None:
        if all(state["guessed"].values()):
            state["finished"] = True
            return
        n = len(state["players"])
        for offset in range(1, n + 1):
            nxt = (state["active_player_index"] + offset) % n
            if not state["guessed"][state["players"][nxt]["id"]]:
                state["active_player_index"] = nxt
                return

    def apply_action(self, state: dict[str, Any], player_id: str, action: dict[str, Any]) -> dict[str, Any]:
        atype = action["type"]
        if atype == "ask_question":
            state["question_count"][player_id] += 1
            state["questions"].append({"player_id": player_id, "question": str(action["question"]).strip(), "replies": []})
        elif atype == "answer_question" and state["questions"]:
            state["questions"][-1]["replies"].append({"player_id": player_id, "reply": str(action.get("reply", "Yes"))})
        elif atype == "guess_identity":
            guess = str(action["guess"]).strip().lower()
            target = state["identities"][player_id].lower()
            if guess == target:
                state["guessed"][player_id] = True
                pts = max(1, 10 - state["question_count"][player_id])
                state["scores"][player_id] = pts
                self._advance_turn(state)
            else:
                self._advance_turn(state)
        elif atype == "end_turn":
            self._advance_turn(state)
        return state

    def get_player_view(self, state: dict[str, Any], player_id: str) -> dict[str, Any]:
        # Player never sees their own unguessed identity!
        visible_identities = {
            pid: ident if (pid != player_id or state["guessed"].get(pid) or state["finished"]) else None
            for pid, ident in state["identities"].items()
        }
        return {
            "game_id": state["game_id"],
            "active_player_id": state["players"][state["active_player_index"]]["id"],
            "identities": visible_identities,
            "guessed": state["guessed"],
            "questions": state["questions"][-5:],
            "players": state["players"],
            "scores": state["scores"],
            "finished": state["finished"],
        }

    def check_completion(self, state: dict[str, Any]) -> bool:
        return state["finished"]

    def calculate_results(self, state: dict[str, Any]) -> dict[str, Any]:
        return {"scores": state["scores"], "identities": state["identities"]}
