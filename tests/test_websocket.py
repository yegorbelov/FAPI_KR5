def test_connect_to_room(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        event = ws.receive_json()
        assert event["type"] == "join"
        assert event["room_id"] == "python"
        assert event["username"] == "alice"


def test_send_and_receive_message(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        ws.receive_json()

        ws.send_json({"type": "message", "text": "Всем привет"})
        message = ws.receive_json()
        assert message == {
            "type": "message",
            "room_id": "python",
            "username": "alice",
            "text": "Всем привет",
        }


def test_two_clients_receive_same_message(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws1:
        ws1.receive_json()
        with client.websocket_connect("/ws/rooms/python?username=bob") as ws2:
            ws2.receive_json()
            ws1.receive_json()

            ws1.send_json({"type": "message", "text": "Hello room"})
            msg1 = ws1.receive_json()
            msg2 = ws2.receive_json()

            assert msg1 == msg2
            assert msg1["text"] == "Hello room"


def test_different_rooms_do_not_receive_messages(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws1:
        ws1.receive_json()
        with client.websocket_connect("/ws/rooms/java?username=bob") as ws2:
            ws2.receive_json()

            ws1.send_json({"type": "message", "text": "Python only"})
            msg = ws1.receive_json()
            assert msg["room_id"] == "python"

            ws2.send_json({"type": "message", "text": "Java only"})
            msg2 = ws2.receive_json()
            assert msg2["room_id"] == "java"


def test_too_long_message_returns_error(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        ws.receive_json()

        ws.send_json({"type": "message", "text": "x" * 301})
        error = ws.receive_json()
        assert error == {"type": "error", "detail": "Message is too long"}


def test_user_removed_after_disconnect(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        ws.receive_json()

    response = client.get("/rooms/python/users")
    assert response.status_code == 200
    assert response.json() == {"room_id": "python", "users": []}
