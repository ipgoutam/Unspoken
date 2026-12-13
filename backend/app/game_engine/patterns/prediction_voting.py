import random
from typing import Any
from app.game_engine.base import BaseGameEngine


class PredictionVotingEngine(BaseGameEngine):
    """Reusable engine for subject/target private answer + others predict/vote + reveal."""

    def __init__(self, game_id: str, bank: list[dict[str, Any]], max_rounds: int = 10):
        self.game_id = game_id
        self.bank = bank
        self.max_rounds = max_rounds

    def create_initial_state(self, players: list[dict[str, Any]], settings: dict[str, Any]) -> dict[str, Any]:
        selected = random.sample(self.bank, k=min(self.max_rounds, len(self.bank)))
        return {
            "game_id": self.game_id,
            "players": players,
            "prompts": selected,
            "current_index": 0,
            "subject_index": 0,
            "phase": "subject_answer",
            "subject_answer": None,
            "predictions": {},
            "scores": {p["id"]: 0 for p in players},
            "finished": False,
        }

    def validate_action(self, state: dict[str, Any], player_id: str, action: dict[str, Any]) -> tuple[bool, str | None]:
        if state["finished"]:
            return False, "Game is already finished"
        subject_id = state["players"][state["subject_index"]]["id"]
        phase = state["phase"]

        if phase == "subject_answer":
            if player_id != subject_id:
                return False, "Waiting for subject to answer"
            if action.get("type") != "submit_subject":
                return False, "Expected submit_subject"
            if not str(action.get("answer", "")).strip():
                return False, "Answer cannot be empty"
            return True, None

        if phase == "predicting":
            if player_id == subject_id:
                return False, "Subject cannot predict their own answer"
            if player_id in state["predictions"]:
                return False, "Already submitted prediction"
            if action.get("type") != "submit_prediction":
                return False, "Expected submit_prediction"
            if not str(action.get("prediction", "")).strip():
                return False, "Prediction cannot be empty"
            return True, None

        if phase == "reveal":
            if action.get("type") != "next_round":
                return False, "Expected next_round"
            return True, None

        return False, "Invalid phase"

    def apply_action(self, state: dict[str, Any], player_id: str, action: dict[str, Any]) -> dict[str, Any]:
        phase = state["phase"]
        if phase == "subject_answer":
            state["subject_answer"] = str(action["answer"]).strip()
            state["phase"] = "predicting"
        elif phase == "predicting":
            state["predictions"][player_id] = str(action["prediction"]).strip()
            if len(state["predictions"]) >= len(state["players"]) - 1:
                # Score exact/case-insensitive matches
                target = (state["subject_answer"] or "").lower()
                for pid, pred in state["predictions"].items():
                    if pred.lower() == target:
                        state["scores"][pid] = state["scores"].get(pid, 0) + 1
                state["phase"] = "reveal"
        elif phase == "reveal":
            if state["current_index"] + 1 >= len(state["prompts"]):
                state["finished"] = True
            else:
                state["current_index"] += 1
                state["subject_index"] = (state["subject_index"] + 1) % len(state["players"])
                state["phase"] = "subject_answer"
                state["subject_answer"] = None
                state["predictions"] = {}
        return state

    def get_player_view(self, state: dict[str, Any], player_id: str) -> dict[str, Any]:
        subject = state["players"][state["subject_index"]]
        is_reveal = state["phase"] == "reveal" or state["finished"]
        return {
            "game_id": state["game_id"],
            "current_index": state["current_index"],
            "total_rounds": len(state["prompts"]),
            "current_prompt": None if state["finished"] else state["prompts"][state["current_index"]],
            "subject_id": subject["id"],
            "subject_name": subject["name"],
            "phase": state["phase"],
            "players": state["players"],
            "subject_answer": state["subject_answer"] if (is_reveal or player_id == subject["id"]) else None,
            "predictions": state["predictions"] if is_reveal else None,
            "submitted_predictor_ids": list(state["predictions"].keys()),
            "scores": state["scores"],
            "finished": state["finished"],
        }

    def check_completion(self, state: dict[str, Any]) -> bool:
        return state["finished"]

    def calculate_results(self, state: dict[str, Any]) -> dict[str, Any]:
        return {"scores": state["scores"]}
