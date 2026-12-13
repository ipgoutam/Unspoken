import random
from typing import Any
from app.game_engine.base import BaseGameEngine


class SecretFactsEngine(BaseGameEngine):
    game_id = "secret-facts"

    def create_initial_state(self, players: list[dict[str, Any]], settings: dict[str, Any]) -> dict[str, Any]:
        return {
            "game_id": self.game_id,
            "players": players,
            "phase": "submitting",
            "submitted_facts": {},
            "fact_pool": [],
            "current_index": 0,
            "guesses": {},
            "scores": {p["id"]: 0 for p in players},
            "finished": False,
        }

    def validate_action(self, state: dict[str, Any], player_id: str, action: dict[str, Any]) -> tuple[bool, str | None]:
        if state["finished"]:
            return False, "Game is already finished"
        phase = state["phase"]
        atype = action.get("type")

        if phase == "submitting":
            if atype != "submit_facts":
                return False, "Expected submit_facts"
            facts = [str(f).strip() for f in action.get("facts", []) if str(f).strip()]
            if len(facts) < 1 or len(facts) > 2:
                return False, "Submit 1 or 2 personal facts"
            return True, None

        if phase == "guessing":
            if atype != "guess_owner":
                return False, "Expected guess_owner"
            current_fact = state["fact_pool"][state["current_index"]]
            if player_id == current_fact["owner_id"]:
                return False, "Owner cannot guess their own fact"
            if player_id in state["guesses"]:
                return False, "Already guessed"
            return True, None

        if phase == "reveal":
            if atype != "next_fact":
                return False, "Expected next_fact"
            return True, None

        return False, "Invalid phase"

    def apply_action(self, state: dict[str, Any], player_id: str, action: dict[str, Any]) -> dict[str, Any]:
        phase = state["phase"]
        if phase == "submitting":
            facts = [str(f).strip() for f in action["facts"] if str(f).strip()]
            state["submitted_facts"][player_id] = facts
            if len(state["submitted_facts"]) >= len(state["players"]):
                pool = []
                for pid, flist in state["submitted_facts"].items():
                    for text in flist:
                        pool.append({"owner_id": pid, "text": text})
                random.shuffle(pool)
                state["fact_pool"] = pool[:10]
                state["phase"] = "guessing"
        elif phase == "guessing":
            state["guesses"][player_id] = action["owner_id"]
            if len(state["guesses"]) >= len(state["players"]) - 1:
                actual_owner = state["fact_pool"][state["current_index"]]["owner_id"]
                for pid, guessed_owner in state["guesses"].items():
                    if guessed_owner == actual_owner:
                        state["scores"][pid] = state["scores"].get(pid, 0) + 1
                state["phase"] = "reveal"
        elif phase == "reveal":
            if state["current_index"] + 1 >= len(state["fact_pool"]):
                state["finished"] = True
            else:
                state["current_index"] += 1
                state["guesses"] = {}
                state["phase"] = "guessing"
        return state

    def get_player_view(self, state: dict[str, Any], player_id: str) -> dict[str, Any]:
        phase = state["phase"]
        current_fact = None
        actual_owner = None
        if state["fact_pool"] and not state["finished"]:
            f = state["fact_pool"][state["current_index"]]
            current_fact = f["text"]
            if phase == "reveal":
                actual_owner = f["owner_id"]
        return {
            "game_id": state["game_id"],
            "phase": phase,
            "current_index": state["current_index"],
            "total_facts": len(state["fact_pool"]),
            "current_fact": current_fact,
            "actual_owner": actual_owner,
            "guesses": state["guesses"] if phase == "reveal" else None,
            "players": state["players"],
            "scores": state["scores"],
            "finished": state["finished"],
        }

    def check_completion(self, state: dict[str, Any]) -> bool:
        return state["finished"]

    def calculate_results(self, state: dict[str, Any]) -> dict[str, Any]:
        return {"scores": state["scores"]}
