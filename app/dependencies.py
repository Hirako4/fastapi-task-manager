from fastapi import Header, HTTPException, Depends
from typing import Optional
from app.schemas import User
from app.storage import storage, TaskStorage


def get_current_user(
    x_user_id: Optional[str] = Header(None, alias="X-User-Id"),
    x_user_role: Optional[str] = Header("user", alias="X-User-Role")
) -> User:
    """Получает текущего пользователя из заголовков"""
    if not x_user_id:
        raise HTTPException(status_code=401, detail="X-User-Id header is required")
    try:
        user_id = int(x_user_id)
    except (ValueError, TypeError):
        raise HTTPException(status_code=401, detail="X-User-Id must be an integer")
    
    return User(id=user_id, role=x_user_role or "user")


def require_admin(current_user: User = Depends(get_current_user)) -> User:
    """Проверяет, что пользователь — админ"""
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    return current_user


def get_storage() -> TaskStorage:
    """Возвращает хранилище задач"""
    return storage