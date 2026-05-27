from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, Literal
from enum import Enum


# ==================== Enums ====================
class TaskStatus(str, Enum):
    """Возможные статусы задачи"""
    todo = "todo"
    in_progress = "in_progress"
    done = "done"


# ==================== Task Schemas ====================
class TaskCreate(BaseModel):
    """Схема для создания новой задачи"""
    title: str = Field(..., min_length=3, max_length=80, description="Название задачи (3-80 символов)")
    description: Optional[str] = Field(None, description="Описание задачи")
    status: TaskStatus = Field(default=TaskStatus.todo, description="Статус задачи")
    priority: int = Field(..., ge=1, le=5, description="Приоритет от 1 до 5")


class TaskUpdateStatus(BaseModel):
    """Схема для обновления статуса задачи"""
    status: TaskStatus


class TaskResponse(BaseModel):
    """Схема ответа с данными задачи"""
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    title: str
    description: Optional[str]
    status: TaskStatus
    priority: int
    owner_id: int


# ==================== User Schemas ====================
class User(BaseModel):
    """Схема пользователя для авторизации"""
    id: int
    role: str = "user"


# ==================== Health Check Schema ====================
class HealthResponse(BaseModel):
    """Схема ответа для эндпоинта /health"""
    status: str
    env: Optional[str] = None


# ==================== Room/Users Schema ====================
class RoomUsersResponse(BaseModel):
    """Схема ответа со списком пользователей в комнате"""
    room_id: str
    users: list[str]


# ==================== WebSocket Message Schemas ====================
class WebSocketMessage(BaseModel):
    """Схема входящего WebSocket-сообщения"""
    type: str
    text: Optional[str] = None


class WebSocketError(BaseModel):
    """Схема ошибки WebSocket"""
    type: str = "error"
    detail: str


class WebSocketSystemMessage(BaseModel):
    """Схема системного сообщения (подключение/отключение)"""
    type: str = "system"
    room_id: str
    username: str
    text: str


class WebSocketChatMessage(BaseModel):
    """Схема сообщения чата"""
    type: str = "message"
    room_id: str
    username: str
    text: str