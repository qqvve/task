from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError, VerificationError
from app.users.models import User
from app.users.schemas import UserCreate, UserUpdate

password_hasher = PasswordHasher()


def register_user(db: Session, data: UserCreate) -> User:
    user = User(username=data.username, password_hash=password_hasher.hash(data.password))
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Имя пользователя уже занято")
    db.refresh(user)
    return user


def update_profile(db: Session, user: User, data: UserUpdate) -> User:
    user.username = data.username
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Имя пользователя уже занято")
    db.refresh(user)
    return user
