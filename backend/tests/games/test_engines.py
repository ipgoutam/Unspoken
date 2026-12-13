from app.game_engine.catalogue import GAME_CATALOGUE
from app.game_engine.registry import get_game_engine, list_registered_game_ids


def test_all_30_games_are_registered():
    catalogue_ids = {g.id for g in GAME_CATALOGUE}
    registered_ids = set(list_registered_game_ids())
    assert len(catalogue_ids) == 30
    assert catalogue_ids == registered_ids


def test_this_or_that_simultaneous_reveal():
    engine = get_game_engine("this-or-that")
    players = [{"id": "p1", "name": "Alex"}, {"id": "p2", "name": "Sam"}]
    state = engine.create_initial_state(players, {})

    ok, _ = engine.validate_action(state, "p1", {"type": "submit_choice", "choice": "A"})
    assert ok
    state = engine.apply_action(state, "p1", {"type": "submit_choice", "choice": "A"})

    view_p2 = engine.get_player_view(state, "p2")
    assert view_p2["revealed_choices"] is None

    state = engine.apply_action(state, "p2", {"type": "submit_choice", "choice": "B"})
    view_p1 = engine.get_player_view(state, "p1")
    assert view_p1["phase"] == "reveal"
    assert view_p1["revealed_choices"] == {"p1": "A", "p2": "B"}


def test_twenty_questions_turn_validation():
    engine = get_game_engine("20-questions")
    players = [{"id": "p1", "name": "Alex"}, {"id": "p2", "name": "Sam"}]
    state = engine.create_initial_state(players, {})

    ok, err = engine.validate_action(state, "p2", {"type": "submit_answer", "answer": "Hello"})
    assert not ok
    assert "not your turn" in err.lower()


def test_memory_match_hides_unflipped_cards():
    engine = get_game_engine("memory-match")
    players = [{"id": "p1", "name": "Alex"}, {"id": "p2", "name": "Sam"}]
    state = engine.create_initial_state(players, {"pairs": 4})

    view = engine.get_player_view(state, "p1")
    assert all(c["symbol"] is None for c in view["cards"])

    state = engine.apply_action(state, "p1", {"type": "flip_card", "index": 0})
    view_after = engine.get_player_view(state, "p1")
    assert view_after["cards"][0]["symbol"] is not None
    assert view_after["cards"][1]["symbol"] is None


def test_who_am_i_hides_own_identity():
    engine = get_game_engine("who-am-i")
    players = [{"id": "p1", "name": "Alex"}, {"id": "p2", "name": "Sam"}]
    state = engine.create_initial_state(players, {})

    v1 = engine.get_player_view(state, "p1")
    assert v1["identities"]["p1"] is None
    assert v1["identities"]["p2"] is not None


def test_uno_private_hands_and_draw():
    engine = get_game_engine("uno")
    players = [{"id": "p1", "name": "Alex"}, {"id": "p2", "name": "Sam"}]
    state = engine.create_initial_state(players, {})

    v1 = engine.get_player_view(state, "p1")
    assert len(v1["my_hand"]) == 7
    assert v1["card_counts"]["p2"] == 7

    ok, _ = engine.validate_action(state, "p1", {"type": "draw_card"})
    assert ok
    state = engine.apply_action(state, "p1", {"type": "draw_card"})
    v1_after = engine.get_player_view(state, "p1")
    assert len(v1_after["my_hand"]) == 8
    assert v1_after["active_player_id"] == "p2"


def test_ludo_roll_and_turn_validation():
    engine = get_game_engine("ludo")
    players = [{"id": "p1", "name": "Alex"}, {"id": "p2", "name": "Sam"}]
    state = engine.create_initial_state(players, {})

    ok, _ = engine.validate_action(state, "p2", {"type": "roll_dice"})
    assert not ok

    ok, _ = engine.validate_action(state, "p1", {"type": "roll_dice"})
    assert ok


def test_rps_tournament_bracket():
    engine = get_game_engine("rock-paper-scissors")
    players = [{"id": "p1", "name": "Alex"}, {"id": "p2", "name": "Sam"}]
    state = engine.create_initial_state(players, {})

    state = engine.apply_action(state, "p1", {"type": "choose", "choice": "rock"})
    state = engine.apply_action(state, "p2", {"type": "choose", "choice": "scissors"})
    assert engine.check_completion(state)
    assert state["champion"] == "p1"
