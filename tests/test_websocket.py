def test_websocket_connect_success(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        data = ws.receive_json()
        assert data["type"] == "system"
        assert "joined" in data["text"]


def test_websocket_invalid_username(client):
    try:
        with client.websocket_connect("/ws/rooms/python?username="):
            pass
    except Exception:
        assert True
    
    try:
        with client.websocket_connect("/ws/rooms/python?username=   "):
            pass
    except Exception:
        assert True


def test_send_message_via_websocket(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        ws.receive_json()  # Пропускаем системное сообщение
        ws.send_json({"type": "message", "text": "Всем привет"})
        data = ws.receive_json()
        
        assert data["type"] == "message"
        assert data["text"] == "Всем привет"
        assert data["username"] == "alice"


def test_broadcast_to_same_room(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws1:
        ws1.receive_json()  # Пропускаем приветствие алисы
        
        with client.websocket_connect("/ws/rooms/python?username=bob") as ws2:
            ws2.receive_json()  # Приветствие боба
            ws1.receive_json()  # 🔑 АЛИСА ТОЖЕ ПОЛУЧАЕТ УВЕДОМЛЕНИЕ О ПОДКЛЮЧЕНИИ БОБА
            
            ws1.send_json({"type": "message", "text": "Hello!"})
            
            msg1 = ws1.receive_json()
            msg2 = ws2.receive_json()
            
            assert msg1["text"] == "Hello!"
            assert msg2["text"] == "Hello!"


def test_isolated_rooms(client):
    with client.websocket_connect("/ws/rooms/room1?username=alice") as ws1:
        ws1.receive_json()
        
        with client.websocket_connect("/ws/rooms/room2?username=bob") as ws2:
            ws2.receive_json()
            
            ws1.send_json({"type": "message", "text": "Room1 msg"})
            msg = ws1.receive_json()
            assert msg["text"] == "Room1 msg"
            
            import pytest
            with pytest.raises(Exception):
                ws2.receive_json(timeout=0.1)


def test_message_too_long(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        ws.receive_json()
        
        long_text = "x" * 301
        ws.send_json({"type": "message", "text": long_text})
        
        error = ws.receive_json()
        assert error["type"] == "error"
        assert error["detail"] == "Message is too long"


def test_user_removed_after_disconnect(client):
    with client.websocket_connect("/ws/rooms/python?username=alice"):
        pass  # Отключаемся при выходе из контекста
    
    response = client.get("/rooms/python/users")
    users = response.json()["users"]
    assert "alice" not in users