import random
from typing import Any
from app.game_engine.base import BaseGameEngine

TIMELINES = [
    {
        "title": "History of Communication",
        "events": ["Printing Press (1440)", "Telegraph (1837)", "Telephone (1876)", "World Wide Web (1989)", "First Smartphone (2007)"],
    },
    {
        "title": "Space Exploration Milestones",
        "events": ["Sputnik 1 Launch (1957)", "Apollo 11 Moon Landing (1969)", "Voyager 1 Launch (1977)", "Hubble Telescope (1990)", "James Webb Telescope (2021)"],
    },
    {
        "title": "Animated Classics",
        "events": ["Snow White (1937)", "The Lion King (1994)", "Toy Story (1995)", "Spirited Away (2001)", "Frozen (2013)"],
    },
]


class TimelineChallengeEngine(BaseGameEngine):
    game_id = "timeline-challenge"

    def create_initial_state(self, players: list[dict[str, Any]], settings: dict[str, Any]) -> dict[str, Any]:
        selected = random.sample(TIMELINES, k=min(10, len(TIMELINES)))
        puzzles = []
        for t in selected:
            shuffled = list(t["events"])
            random.shuffle(shuffled)
            puzzles.append({"title": t["title"], "correct_order": t["events"], "shuffled": shuffled})
        return {
            "game_id": self.game_id,
            "players": players,
            "puzzles": puzzles,
            "current_index": 0,
            "phase": "ordering",
            "submissions": {},
            "scores": {p["id"]: 0 for p in players},
            "finished": False,
        }

    def validate_action(self, state: dict[str, Any], player_id: str, action: dict[str, Any]) -> tuple[bool, str | None]:
        if state["finished"]:
            return False, "Game is already finished"
        if state["phase"] == "ordering":
            if action.get("type") != "submit_order":
                return False, "Expected submit_order"
            if player_id in state["submissions"]:
                return False, "Already submitted"
            order = action.get("order")
            correct = state["puzzles"][state["current_index"]]["correct_order"]
            if not isinstance(order, list) or sorted(order) != sorted(correct):
                return False, "Order must contain all 5 timeline events"
            return True, None
        if state["phase"] == "reveal":
            if action.get("type") != "next_round":
                return False, "Expected next_round"
            return True, None
        return False, "Invalid phase"

    def apply_action(self, state: dict[str, Any], player_id: str, action: dict[str, Any]) -> dict[str, Any]:
        if state["phase"] == "ordering":
            state["submissions"][player_id] = action["order"]
            if len(state["submissions"]) >= len(state["players"]):
                correct = state["puzzles"][state["current_index"]]["correct_order"]
                for pid, order in state["submissions"].items():
                    matches = sum(1 for a, b in zip(order, correct) if a == b)
                    state["scores"][pid] = state["scores"].get(pid, 0) + matches
                state["phase"] = "reveal"
        elif state["phase"] == "reveal":
            if state["current_index"] + 1 >= len(state["puzzles"]):
                state["finished"] = True
            else:
                state["current_index"] += 1
                state["submissions"] = {}
                state["phase"] = "ordering"
        return state

    def get_player_view(self, state: dict[str, Any], player_id: str) -> dict[str, Any]:
        puzzle = None if state["finished"] else state["puzzles"][state["current_index"]]
        reveal = state["phase"] == "reveal" or state["finished"]
        return {
            "game_id": state["game_id"],
            "current_index": state["current_index"],
            "total_rounds": len(state["puzzles"]),
            "title": puzzle["title"] if puzzle else None,
            "shuffled_events": puzzle["shuffled"] if puzzle else None,
            "correct_order": puzzle["correct_order"] if (puzzle and reveal) else None,
            "phase": state["phase"],
            "submissions": state["submissions"] if reveal else None,
            "players": state["players"],
            "scores": state["scores"],
            "finished": state["finished"],
        }

    def check_completion(self, state: dict[str, Any]) -> bool:
        return state["finished"]

    def calculate_results(self, state: dict[str, Any]) -> dict[str, Any]:
        return {"scores": state["scores"]}
