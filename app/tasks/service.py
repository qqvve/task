from datetime import datetime, timezone
from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session
from app.tasks.models import Task
from app.tasks.schemas import TaskCreate, TaskUpdate
from app.users.models import User


def create_task(db: Session, user: User, data: TaskCreate) -> Task:
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    task = Task(user_id=user.id, **data.model_dump(), created_at=now, updated_at=now)
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


def get_owned_task(db: Session, user: User, task_id: int) -> Task:
    task = db.scalar(select(Task).where(Task.id == task_id, Task.user_id == user.id))
    if task is None:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    return task


def list_tasks(db: Session, user: User, status_filter: str | None, priority: str | None,
               search: str | None, limit: int, offset: int):
    query = select(Task).where(Task.user_id == user.id)
    if status_filter:
        query = query.where(Task.status == status_filter)
    if priority:
        query = query.where(Task.priority == priority)
    if search:
        query = query.where(Task.title.contains(search.strip()))
    total = db.scalar(select(func.count()).select_from(query.subquery())) or 0
    items = db.scalars(query.order_by(Task.id.desc()).offset(offset).limit(limit)).all()
    return {"items": items, "total": total, "limit": limit, "offset": offset}


def update_task(db: Session, task: Task, data: TaskUpdate) -> Task:
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(task, field, value)
    task.updated_at = datetime.now(timezone.utc).replace(tzinfo=None)
    db.commit()
    db.refresh(task)
    return task


def delete_task(db: Session, task: Task) -> None:
    db.delete(task)
    db.commit()
