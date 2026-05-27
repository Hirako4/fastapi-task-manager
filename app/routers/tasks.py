from fastapi import APIRouter, Depends, Query, HTTPException, status
from typing import Optional
from app.schemas import TaskCreate, TaskResponse, TaskUpdateStatus
from app.dependencies import get_current_user, get_storage, User, TaskStorage

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("", status_code=status.HTTP_201_CREATED, response_model=TaskResponse)
def create_task(
    task: TaskCreate,
    current_user: User = Depends(get_current_user),
    db: TaskStorage = Depends(get_storage)
):
    """Создать новую задачу"""
    return db.create(
        owner_id=current_user.id,
        title=task.title,
        description=task.description,
        status=task.status,
        priority=task.priority
    )


@router.get("", response_model=list[TaskResponse])
def get_tasks(
    current_user: User = Depends(get_current_user),
    db: TaskStorage = Depends(get_storage),
    status: Optional[str] = Query(None),  # убрали alias, так надёжнее
    min_priority: Optional[int] = Query(None)
):
    return db.get_by_owner(
        owner_id=current_user.id,
        status=status,
        min_priority=min_priority
    )


@router.get("/{task_id}", response_model=TaskResponse)
def get_task(
    task_id: int,
    current_user: User = Depends(get_current_user),
    db: TaskStorage = Depends(get_storage)
):
    """Получить одну задачу по ID"""
    task = db.get_by_id(task_id)
    if not task or task.owner_id != current_user.id:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.patch("/{task_id}/status", response_model=TaskResponse)
def update_task_status(
    task_id: int,
    status_update: TaskUpdateStatus,
    current_user: User = Depends(get_current_user),
    db: TaskStorage = Depends(get_storage)
):
    """Изменить статус задачи"""
    task = db.get_by_id(task_id)
    if not task or task.owner_id != current_user.id:
        raise HTTPException(status_code=404, detail="Task not found")
    updated = db.update_status(task_id, status_update.status)
    return updated


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: int,
    current_user: User = Depends(get_current_user),
    db: TaskStorage = Depends(get_storage)
):
    """Удалить задачу"""
    task = db.get_by_id(task_id)
    if not task or task.owner_id != current_user.id:
        raise HTTPException(status_code=404, detail="Task not found")
    db.delete(task_id)
    return None