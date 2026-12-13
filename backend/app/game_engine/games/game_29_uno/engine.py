import random
from typing import Any
from app.game_engine.base import BaseGameEngine

COLORS = ["Red", "Green", "Blue", "Yellow"]
VALUES = ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9", "Skip", "Reverse", "Draw2"]


def _build_deck() -> list[dict[str, str]]:
    deck = []
    for color in COLORS:
        for val in VALUES:
            deck.append({"color": color, "value": val})
            if val != "0":
                deck.append({"color": color, "value": val})
    for _ in range(4):
        deck.append({"color": "Wild", "value": "Wild"})
        deck.append({"color": "Wild", "value": "Wild4"})
    random.shuffle(deck)
    return deck


class UnoEngine(BaseGameEngine):
    game_id = "uno"

    def create_initial_state(self, players: list[dict[str, Any]], settings: dict[str, Any]) -> dict[str, Any]:
        deck = _build_deck()
        hands: dict[str, list[dict[str, str]]] = {}
        for p in players:
            hands[p["id"]] = [deck.pop() for _ in range(7)]

        top = deck.pop()
        while top["color"] == "Wild":
            deck.insert(0, top)
            top = deck.pop()

        return {
            "game_id": self.game_id,
            "players": players,
            "deck": deck,
            "discard_pile": [top],
            "active_color": top["color"],
            "hands": hands,
            "turn_index": 0,
            "direction": 1,
            "uno_called": [],
            "pending_wild4": None,
            "winner": None,
            "finished": False,
        }

    def _draw_cards(self, state: dict[str, Any], count: int) -> list[dict[str, str]]:
        drawn = []
        for _ in range(count):
            if not state["deck"]:
                if len(state["discard_pile"]) > 1:
                    top = state["discard_pile"].pop()
                    state["deck"] = state["discard_pile"]
                    random.shuffle(state["deck"])
                    state["discard_pile"] = [top]
                else:
                    state["deck"] = _build_deck()
            drawn.append(state["deck"].pop())
        return drawn

    def _is_playable(self, card: dict[str, str], state: dict[str, Any]) -> bool:
        top = state["discard_pile"][-1]
        return card["color"] == "Wild" or card["color"] == state["active_color"] or card["value"] == top["value"]

    def _advance(self, state: dict[str, Any], steps: int = 1) -> None:
        n = len(state["players"])
        state["turn_index"] = (state["turn_index"] + steps * state["direction"] + n * 4) % n

    def validate_action(self, state: dict[str, Any], player_id: str, action: dict[str, Any]) -> tuple[bool, str | None]:
        if state["finished"]:
            return False, "Game is already finished"
        atype = action.get("type")
        active_id = state["players"][state["turn_index"]]["id"]

        if atype == "call_uno":
            if len(state["hands"].get(player_id, [])) > 2:
                return False, "Can only call UNO with 1 or 2 cards"
            return True, None

        if atype == "catch_uno":
            target_id = action.get("target_id")
            if len(state["hands"].get(target_id, [])) != 1 or target_id in state["uno_called"]:
                return False, "Player cannot be caught for UNO"
            return True, None

        if atype == "challenge_wild4":
            pw = state.get("pending_wild4")
            if not pw or player_id != active_id:
                return False, "No Wild Draw Four available to challenge"
            return True, None

        if player_id != active_id:
            return False, "It is not your turn"

        if atype == "play_card":
            idx = action.get("card_index")
            hand = state["hands"][player_id]
            if not isinstance(idx, int) or idx < 0 or idx >= len(hand):
                return False, "Invalid card index"
            card = hand[idx]
            if not self._is_playable(card, state):
                return False, "Card does not match colour, number, or symbol"
            if card["color"] == "Wild" and action.get("chosen_color") not in COLORS:
                return False, "Must choose Red, Green, Blue, or Yellow for Wild"
            return True, None

        if atype == "draw_card":
            return True, None

        return False, "Invalid action"

    def apply_action(self, state: dict[str, Any], player_id: str, action: dict[str, Any]) -> dict[str, Any]:
        atype = action["type"]

        if atype == "call_uno":
            if player_id not in state["uno_called"]:
                state["uno_called"].append(player_id)
            return state

        if atype == "catch_uno":
            target_id = action["target_id"]
            state["hands"][target_id].extend(self._draw_cards(state, 2))
            return state

        if atype == "challenge_wild4":
            pw = state["pending_wild4"]
            state["pending_wild4"] = None
            if pw["had_matching_color"]:
                # Illegal Wild4: offender draws 4
                state["hands"][pw["played_by"]].extend(self._draw_cards(state, 4))
            else:
                # Legal Wild4: challenger draws 6 (4 + 2 penalty) and loses turn
                state["hands"][player_id].extend(self._draw_cards(state, 6))
                self._advance(state, 1)
            return state

        if atype == "draw_card":
            state["pending_wild4"] = None
            drawn = self._draw_cards(state, 1)
            state["hands"][player_id].extend(drawn)
            if player_id in state["uno_called"]:
                state["uno_called"].remove(player_id)
            self._advance(state, 1)
            return state

        if atype == "play_card":
            state["pending_wild4"] = None
            hand = state["hands"][player_id]
            had_color_before = any(c["color"] == state["active_color"] for c in hand)
            card = hand.pop(action["card_index"])
            state["discard_pile"].append(card)
            state["active_color"] = action["chosen_color"] if card["color"] == "Wild" else card["color"]

            if len(hand) == 0:
                state["winner"] = player_id
                state["finished"] = True
                return state

            if len(hand) != 1 and player_id in state["uno_called"]:
                state["uno_called"].remove(player_id)

            val = card["value"]
            if val == "7" and action.get("swap_with") in state["hands"]:
                target = action["swap_with"]
                state["hands"][player_id], state["hands"][target] = state["hands"][target], state["hands"][player_id]
            elif val == "0":
                ids = [p["id"] for p in state["players"]]
                hands_copy = [state["hands"][pid] for pid in ids]
                if state["direction"] == 1:
                    rotated = [hands_copy[-1]] + hands_copy[:-1]
                else:
                    rotated = hands_copy[1:] + [hands_copy[0]]
                for pid, h in zip(ids, rotated):
                    state["hands"][pid] = h

            if val == "Reverse":
                if len(state["players"]) == 2:
                    self._advance(state, 2)
                else:
                    state["direction"] *= -1
                    self._advance(state, 1)
            elif val == "Skip":
                self._advance(state, 2)
            elif val == "Draw2":
                self._advance(state, 1)
                victim = state["players"][state["turn_index"]]["id"]
                state["hands"][victim].extend(self._draw_cards(state, 2))
                self._advance(state, 1)
            elif val == "Wild4":
                self._advance(state, 1)
                victim = state["players"][state["turn_index"]]["id"]
                state["pending_wild4"] = {"played_by": player_id, "had_matching_color": had_color_before}
                state["hands"][victim].extend(self._draw_cards(state, 4))
            else:
                self._advance(state, 1)
        return state

    def get_player_view(self, state: dict[str, Any], player_id: str) -> dict[str, Any]:
        return {
            "game_id": state["game_id"],
            "active_player_id": state["players"][state["turn_index"]]["id"],
            "direction": state["direction"],
            "top_card": state["discard_pile"][-1],
            "active_color": state["active_color"],
            "my_hand": state["hands"].get(player_id, []),
            "card_counts": {pid: len(h) for pid, h in state["hands"].items()},
            "uno_called": state["uno_called"],
            "can_challenge_wild4": bool(state["pending_wild4"] and state["players"][state["turn_index"]]["id"] == player_id),
            "winner": state["winner"],
            "players": state["players"],
            "finished": state["finished"],
        }

    def check_completion(self, state: dict[str, Any]) -> bool:
        return state["finished"]

    def calculate_results(self, state: dict[str, Any]) -> dict[str, Any]:
        return {"winner": state["winner"]}
