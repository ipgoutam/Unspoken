from fastapi.testclient import TestClient
from app.main import app


def test_websocket_online_room_game_flow():
    with TestClient(app) as client:
        create_res = client.post("/api/v1/rooms", json={"game_id": "this-or-that", "host_name": "Alex"})
        assert create_res.status_code == 201
        room_data = create_res.json()
        code = room_data["code"]
        p1_id = room_data["player_id"]

        join_res = client.post(f"/api/v1/rooms/{code}/join", json={"player_name": "Sam"})
        assert join_res.status_code == 200
        p2_id = join_res.json()["player_id"]

        with client.websocket_connect(f"/ws/rooms/{code}/{p1_id}") as ws1:
            msg_join1 = ws1.receive_json()
            assert msg_join1["type"] == "player.joined"

            with client.websocket_connect(f"/ws/rooms/{code}/{p2_id}") as ws2:
                # ws1 and ws2 receive player.joined for p2
                assert ws1.receive_json()["type"] == "player.joined"
                assert ws2.receive_json()["type"] == "player.joined"

                # Non-host cannot start
                ws2.send_json({"type": "game.start", "version": 1, "payload": {}})
                err_msg = ws2.receive_json()
                assert err_msg["type"] == "error"

                # Host starts game
                ws1.send_json({"type": "game.start", "version": 1, "payload": {}})
                assert ws1.receive_json()["type"] == "game.started"
                assert ws2.receive_json()["type"] == "game.started"

                state1 = ws1.receive_json()
                state2 = ws2.receive_json()
                assert state1["type"] == "game.state.updated"
                assert state2["type"] == "game.state.updated"

                # Player 1 submits choice A; must remain hidden from Player 2 until P2 submits
                ws1.send_json({"type": "game.action", "version": 1, "payload": {"type": "submit_choice", "choice": "A"}})
                ws1_after = ws1.receive_json()
                ws2_after = ws2.receive_json()
                assert ws2_after["payload"]["revealed_choices"] is None
                assert ws1_after["payload"]["my_choice"] == "A"

                # Player 2 submits choice B -> reveal!
                ws2.send_json({"type": "game.action", "version": 1, "payload": {"type": "submit_choice", "choice": "B"}})
                ws1_reveal = ws1.receive_json()
                ws2_reveal = ws2.receive_json()
                assert ws1_reveal["payload"]["phase"] == "reveal"
                assert ws2_reveal["payload"]["revealed_choices"] == {p1_id: "A", p2_id: "B"}
