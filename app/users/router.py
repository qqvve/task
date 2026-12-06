from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.auth.dependencies import get_current_user
from app.users.models import User
from app.users.schemas import UserCreate, UserResponse, UserUpdate
from app.users.service import register_user, update_profile

router = APIRouter(prefix="/api/users", tags=["Пользователи"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED, summary="Регистрация")
def register(data: UserCreate, db: Session = Depends(get_db)):
    return register_user(db, data)


@router.get("/me", response_model=UserResponse, summary="Мой профиль")
def my_profile(current_user: User = Depends(get_current_user)):
    return current_user


@router.patch("/me", response_model=UserResponse, summary="Изменить имя пользователя")
def edit_profile(data: UserUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return update_profile(db, current_user, data)
