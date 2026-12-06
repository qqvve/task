from typing import Literal
from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.auth.dependencies import get_current_user
from app.users.models import User
from app.tasks.schemas import TaskCreate, TaskListResponse, TaskResponse, TaskUpdate
from app.tasks.service import create_task, delete_task, get_owned_task, list_tasks, update_task

router = APIRouter(prefix="/api/tasks", tags=["Задачи"])


@router.post("", response_model=TaskResponse, status_code=status.HTTP_201_CREATED, summary="Создать задачу")
def add_task(data: TaskCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return create_task(db, user, data)


@router.get("", response_model=TaskListResponse, summary="Список моих задач")
def get_tasks(
    status_filter: Literal["pending", "in_progress", "completed"] | None = Query(default=None, alias="status"),
    priority: Literal["low", "medium", "high"] | None = None,
    search: str | None = Query(default=None),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db), user: User = Depends(get_current_user),
):
    if search is not None:
        search = search.strip()
        if not 1 <= len(search) <= 150:
            from fastapi import HTTPException
            raise HTTPException(status_code=422, detail="Параметр search должен содержать 1–150 символов после обрезки пробелов")
    return list_tasks(db, user, status_filter, priority, search, limit, offset)


@router.get("/{task_id}", response_model=TaskResponse, summary="Получить задачу")
def get_task(task_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return get_owned_task(db, user, task_id)


@router.patch("/{task_id}", response_model=TaskResponse, summary="Изменить задачу")
def patch_task(task_id: int, data: TaskUpdate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    task = get_owned_task(db, user, task_id)
    return update_task(db, task, data)


@router.delete("/{task_id}", status_code=204, response_class=Response, summary="Удалить задачу")
def remove_task(task_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    task = get_owned_task(db, user, task_id)
    delete_task(db, task)
    return Response(status_code=204)
