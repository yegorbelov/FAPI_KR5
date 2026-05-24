from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.dependencies import get_current_user, get_storage
from app.schemas import TaskCreate, TaskResponse, TaskStatusUpdate, User
from app.storage import TaskStorage

router = APIRouter(prefix="/tasks", tags=["tasks"])


def _get_user_task(
    storage: TaskStorage, task_id: int, user_id: int
) -> dict:
    task = storage.get_by_id(task_id)
    if task is None or task["owner_id"] != user_id:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.post("", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
def create_task(
    payload: TaskCreate,
    user: User = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage),
) -> dict:
    return storage.create(payload.model_dump(), user.id)


@router.get("", response_model=list[TaskResponse])
def list_tasks(
    status: str | None = Query(None),
    min_priority: int | None = Query(None),
    user: User = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage),
) -> list[dict]:
    return storage.get_all(user.id, status=status, min_priority=min_priority)


@router.get("/{task_id}", response_model=TaskResponse)
def get_task(
    task_id: int,
    user: User = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage),
) -> dict:
    return _get_user_task(storage, task_id, user.id)


@router.patch("/{task_id}/status", response_model=TaskResponse)
def update_task_status(
    task_id: int,
    payload: TaskStatusUpdate,
    user: User = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage),
) -> dict:
    _get_user_task(storage, task_id, user.id)
    updated = storage.update_status(task_id, payload.status)
    assert updated is not None
    return updated


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: int,
    user: User = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage),
) -> None:
    _get_user_task(storage, task_id, user.id)
    storage.delete(task_id)
