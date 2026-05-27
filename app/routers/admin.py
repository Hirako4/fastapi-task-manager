from fastapi import APIRouter, Depends, HTTPException, status
from app.dependencies import require_admin, get_storage, User, TaskStorage
from app.schemas import TaskResponse

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/stats")
def get_stats(
    current_user: User = Depends(require_admin),
    db: TaskStorage = Depends(get_storage)
):
    """Получить статистику по всем задачам"""
    return db.get_all_stats()


@router.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_any_task(
    task_id: int,
    current_user: User = Depends(require_admin),
    db: TaskStorage = Depends(get_storage)
):
    """Удалить любую задачу (для админа)"""
    if not db.delete_any(task_id):
        raise HTTPException(status_code=404, detail="Task not found")
    return None