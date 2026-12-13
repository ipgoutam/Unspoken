import random
from typing import Any
from app.game_engine.base import BaseGameEngine

CAPTION_PROMPTS = [
    {"id": "c1", "style": "Funny", "situation": "When you open the fridge for the fifth time expecting new food to appear."},
    {"id": "c2", "style": "Creative", "situation": "A pigeon confidently walking through automatic supermarket doors."},
    {"id": "c3", "style": "Sarcastic", "situation": "Your friend saying 'I will be ready in 5 minutes' while still in a towel."},
    {"id": "c4", "style": "Unexpected", "situation": "Finding a perfectly wrapped sandwich inside an antique treasure chest."},
    {"id": "c5", "style": "Funny", "situation": "Accidentally waving back at someone who was waving at the person behind you."},
]


class CaptionBattleEngine(BaseGameEngine):
    game_id = "caption-battle"

    def create_initial_state(self, players: list[dict[str, Any]], settings: dict[str, Any]) -> dict[str, Any]:
        prompts = random.sample(CAPTION_PROMPTS, k=min(10, len(CAPTION_PROMPTS)))
        return {
            "game_id": self.game_id,
            "players": players,
            "prompts": prompts,
            "current_index": 0,
            "phase": "writing",
            "captions": {},
            "votes": {},
            "scores": {p["id"]: 0 for p in players},
            "finished": False,
        }

    def validate_action(self, state: dict[str, Any], player_id: str, action: dict[str, Any]) -> tuple[bool, str | None]:
        if state["finished"]:
            return False, "Game is already finished"
        phase = state["phase"]
        atype = action.get("type")
        if phase == "writing":
            if atype != "submit_caption":
                return False, "Expected submit_caption"
            if player_id in state["captions"]:
                return False, "Already submitted caption"
            if not str(action.get("caption", "")).strip():
                return False, "Caption cannot be empty"
            return True, None
        if phase == "voting":
            if atype != "submit_vote":
                return False, "Expected submit_vote"
            if player_id in state["votes"]:
                return False, "Already voted"
            target_id = action.get("target_player_id")
            if target_id == player_id:
                return False, "Cannot vote for your own caption"
            if target_id not in state["captions"]:
                return False, "Invalid caption target"
            return True, None
        if phase == "reveal":
            if atype != "next_round":
                return False, "Expected next_round"
            return True, None
        return False, "Invalid phase"

    def apply_action(self, state: dict[str, Any], player_id: str, action: dict[str, Any]) -> dict[str, Any]:
        phase = state["phase"]
        if phase == "writing":
            state["captions"][player_id] = str(action["caption"]).strip()
            if len(state["captions"]) >= len(state["players"]):
                state["phase"] = "voting"
        elif phase == "voting":
            target = action["target_player_id"]
            state["votes"][player_id] = target
            if len(state["votes"]) >= len(state["players"]):
                for voted_for in state["votes"].values():
                    state["scores"][voted_for] = state["scores"].get(voted_for, 0) + 1
                state["phase"] = "reveal"
        elif phase == "reveal":
            if state["current_index"] + 1 >= len(state["prompts"]):
                state["finished"] = True
            else:
                state["current_index"] += 1
                state["captions"] = {}
                state["votes"] = {}
                state["phase"] = "writing"
        return state

    def get_player_view(self, state: dict[str, Any], player_id: str) -> dict[str, Any]:
        phase = state["phase"]
        anonymous_captions = None
        if phase == "voting":
            # Hide author names during voting; expose anonymous id list
            anonymous_captions = [{"target_id": pid, "text": txt} for pid, txt in state["captions"].items() if pid != player_id]
        return {
            "game_id": state["game_id"],
            "current_index": state["current_index"],
            "total_rounds": len(state["prompts"]),
            "current_prompt": None if state["finished"] else state["prompts"][state["current_index"]],
            "phase": phase,
            "anonymous_captions": anonymous_captions,
            "revealed_captions": state["captions"] if (phase == "reveal" or state["finished"]) else None,
            "votes": state["votes"] if (phase == "reveal" or state["finished"]) else None,
            "players": state["players"],
            "scores": state["scores"],
            "finished": state["finished"],
        }

    def check_completion(self, state: dict[str, Any]) -> bool:
        return state["finished"]

    def calculate_results(self, state: dict[str, Any]) -> dict[str, Any]:
        return {"scores": state["scores"]}
