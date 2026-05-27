from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from app.schemas import HealthResponse, RoomUsersResponse
from app.routers import tasks, users, admin
import os

app = FastAPI(title="Task Manager API")

# Подключаем роутеры
app.include_router(tasks.router)
app.include_router(users.router)
app.include_router(admin.router)

# ✅ Health check (исправлено)
@app.get("/health", response_model=HealthResponse)
def health_check():
    env = os.getenv("APP_ENV", "local")
    return {"status": "ok", "env": env}


# ==================== WebSocket Room Manager ====================
class RoomManager:
    """Менеджер комнат для WebSocket чата"""
    
    def __init__(self):
        self.rooms: dict[str, dict[str, WebSocket]] = {}
    
    def connect(self, room_id: str, username: str, websocket: WebSocket):
        if room_id not in self.rooms:
            self.rooms[room_id] = {}
        self.rooms[room_id][username] = websocket
    
    def disconnect(self, room_id: str, username: str, websocket: WebSocket):
        if room_id in self.rooms and username in self.rooms[room_id]:
            del self.rooms[room_id][username]
            if not self.rooms[room_id]:
                del self.rooms[room_id]
    
    async def broadcast(self, room_id: str, payload: dict):
        """Рассылает сообщение всем клиентам в комнате"""
        if room_id in self.rooms:
            connections = list(self.rooms[room_id].items())
            for username, ws in connections:
                try:
                    await ws.send_json(payload)
                except Exception:
                    pass
    
    def get_users(self, room_id: str) -> list[str]:
        return list(self.rooms.get(room_id, {}).keys())


# Глобальный экземпляр
room_manager = RoomManager()


# ==================== HTTP маршруты для комнат ====================
@app.get("/rooms/{room_id}/users", response_model=RoomUsersResponse)
def get_room_users(room_id: str):
    return {"room_id": room_id, "users": room_manager.get_users(room_id)}


# ==================== WebSocket endpoint ====================
@app.websocket("/ws/rooms/{room_id}")
async def websocket_endpoint(websocket: WebSocket, room_id: str, username: str = ""):
    # Проверка username
    if not username or username.strip() == "":
        await websocket.close(code=1008)
        return
    
    await websocket.accept()
    room_manager.connect(room_id, username, websocket)
    
    # Уведомление о подключении
    await room_manager.broadcast(room_id, {
        "type": "system",
        "room_id": room_id,
        "username": username,
        "text": f"{username} joined the room"
    })
    
    try:
        while True:
            data = await websocket.receive_json()
            
            if data.get("type") == "message":
                text = data.get("text", "")
                
                if len(text) > 300:
                    await websocket.send_json({
                        "type": "error",
                        "detail": "Message is too long"
                    })
                    continue
                
                await room_manager.broadcast(room_id, {
                    "type": "message",
                    "room_id": room_id,
                    "username": username,
                    "text": text
                })
                
    except WebSocketDisconnect:
        pass
    except Exception:
        pass
    finally:
        try:
            await room_manager.broadcast(room_id, {
                "type": "system",
                "room_id": room_id,
                "username": username,
                "text": f"{username} left the room"
            })
        except Exception:
            pass
        room_manager.disconnect(room_id, username, websocket)