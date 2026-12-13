import random
from typing import Any
from app.game_engine.base import BaseGameEngine

QUESTIONS_BANK = [
    {"id": "q1", "category": "Memories", "text": "What is a small childhood memory that still makes you smile?"},
    {"id": "q2", "category": "Friendship", "text": "What quality do you appreciate most in a close friend?"},
    {"id": "q3", "category": "Dreams & Ambitions", "text": "If you could spend a year learning any skill without worrying about money, what would it be?"},
    {"id": "q4", "category": "Personality", "text": "Are you more energized by quiet mornings or late-night conversations?"},
    {"id": "q5", "category": "Funny Moments", "text": "What is the funniest misunderstanding you have ever been part of?"},
    {"id": "q6", "category": "Hypothetical Situations", "text": "If you could teleport anywhere for just one hour today, where would you go?"},
    {"id": "q7", "category": "Deep Conversations", "text": "What is something you used to worry about a lot that no longer bothers you?"},
    {"id": "q8", "category": "Random/Unexpected", "text": "What is an everyday object you think is brilliantly designed?"},
    {"id": "q9", "category": "Memories", "text": "What song instantly takes you back to a specific time in your life?"},
    {"id": "q10", "category": "Friendship", "text": "What is the best piece of advice a friend has ever given you?"},
    {"id": "q11", "category": "Personality", "text": "What is a tiny habit that reliably improves your mood?"},
    {"id": "q12", "category": "Dreams & Ambitions", "text": "What kind of place would you love to wake up in on a Sunday morning?"},
]


class TwentyQuestionsEngine(BaseGameEngine):
    game_id = "20-questions"

    def create_initial_state(self, players: list[dict[str, Any]], settings: dict[str, Any]) -> dict[str, Any]:
        selected = random.sample(QUESTIONS_BANK, k=min(10, len(QUESTIONS_BANK)))
        return {
            "game_id": self.game_id,
            "players": players,
            "questions": selected,
            "current_index": 0,
            "active_player_index": 0,
            "answers": [],
            "finished": False,
        }

    def validate_action(self, state: dict[str, Any], player_id: str, action: dict[str, Any]) -> tuple[bool, str | None]:
        if state["finished"]:
            return False, "Game is already finished"
        active_player = state["players"][state["active_player_index"]]
        if active_player["id"] != player_id:
            return False, "It is not your turn"
        action_type = action.get("type")
        if action_type not in ("submit_answer", "skip"):
            return False, "Invalid action type"
        if action_type == "submit_answer" and not str(action.get("answer", "")).strip():
            return False, "Answer cannot be empty"
        return True, None

    def apply_action(self, state: dict[str, Any], player_id: str, action: dict[str, Any]) -> dict[str, Any]:
        idx = state["current_index"]
        question = state["questions"][idx]
        active_player = state["players"][state["active_player_index"]]
        state["answers"].append({
            "question_id": question["id"],
            "question": question["text"],
            "category": question["category"],
            "player_id": player_id,
            "player_name": active_player["name"],
            "answer": None if action["type"] == "skip" else str(action["answer"]).strip(),
            "skipped": action["type"] == "skip",
        })
        if idx + 1 >= len(state["questions"]):
            state["finished"] = True
        else:
            state["current_index"] = idx + 1
            state["active_player_index"] = (state["active_player_index"] + 1) % len(state["players"])
        return state

    def get_player_view(self, state: dict[str, Any], player_id: str) -> dict[str, Any]:
        return {
            "game_id": state["game_id"],
            "current_index": state["current_index"],
            "total_questions": len(state["questions"]),
            "current_question": None if state["finished"] else state["questions"][state["current_index"]],
            "active_player_id": state["players"][state["active_player_index"]]["id"],
            "players": state["players"],
            "answers": state["answers"],
            "finished": state["finished"],
        }

    def check_completion(self, state: dict[str, Any]) -> bool:
        return state["finished"]

    def calculate_results(self, state: dict[str, Any]) -> dict[str, Any]:
        return {"answers": state["answers"], "scoring": "none"}
