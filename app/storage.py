# Простое in-memory хранилище для обучения
# В реальном проекте здесь был бы PostgreSQL/Redis

from typing import Dict, List, Optional
from app.schemas import TaskResponse, TaskStatus


class TaskStorage:
    def __init__(self):
        self._tasks: Dict[int, dict] = {}
        self._next_id = 1
    
    def create(self, owner_id: int, title: str, description: Optional[str], 
               status: TaskStatus, priority: int) -> TaskResponse:
        task = {
            "id": self._next_id,
            "title": title,
            "description": description,
            "status": status.value if isinstance(status, TaskStatus) else status,
            "priority": priority,
            "owner_id": owner_id
        }
        self._tasks[self._next_id] = task
        self._next_id += 1
        return TaskResponse.model_validate(task)
    
    def get_by_id(self, task_id: int) -> Optional[TaskResponse]:
        task = self._tasks.get(task_id)
        return TaskResponse.model_validate(task) if task else None
    
    def get_by_owner(self, owner_id: int, status: Optional[str] = None, 
                     min_priority: Optional[int] = None) -> List[TaskResponse]:
        tasks = [t for t in self._tasks.values() if t["owner_id"] == owner_id]
        if status is not None:
            # Приводим всё к строке для безопасного сравнения
            target = status.value if hasattr(status, 'value') else str(status)
            tasks = [t for t in tasks if str(t["status"]) == target]
        if min_priority is not None:
            tasks = [t for t in tasks if t["priority"] >= min_priority]
        return [TaskResponse.model_validate(t) for t in tasks]
    
    def update_status(self, task_id: int, status: TaskStatus) -> Optional[TaskResponse]:
        task = self._tasks.get(task_id)
        if not task:
            return None
        task["status"] = status.value if isinstance(status, TaskStatus) else status
        return TaskResponse.model_validate(task)
    
    def delete(self, task_id: int) -> bool:
        return self._tasks.pop(task_id, None) is not None
    
    def delete_any(self, task_id: int) -> bool:
        """Удаление для админа — без проверки владельца"""
        return self._tasks.pop(task_id, None) is not None
    
    def get_all_stats(self) -> dict:
        tasks = list(self._tasks.values())
        by_status = {}
        for t in tasks:
            by_status[t["status"]] = by_status.get(t["status"], 0) + 1
        return {"total_tasks": len(tasks), "by_status": by_status}
    
    def clear(self):
        """Очистка для тестов"""
        self._tasks.clear()
        self._next_id = 1


# Глобальный экземпляр
storage = TaskStorage()