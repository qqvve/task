import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError, VerificationError
from app.auth.models import AuthSession
from app.users.models import User

SESSION_TTL = timedelta(hours=24)
password_hasher = PasswordHasher()


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def token_digest(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def authenticate(db: Session, username: str, password: str) -> tuple[str, AuthSession]:
    user = db.scalar(select(User).where(User.username == username))
    if user is None:
        raise HTTPException(status_code=401, detail="Неверное имя пользователя или пароль", headers={"WWW-Authenticate": "Bearer"})
    try:
        password_valid = password_hasher.verify(user.password_hash, password)
    except (VerifyMismatchError, VerificationError):
        password_valid = False
    if not password_valid:
        raise HTTPException(status_code=401, detail="Неверное имя пользователя или пароль", headers={"WWW-Authenticate": "Bearer"})
    token = secrets.token_urlsafe(32)
    now = utc_now()
    session = AuthSession(user_id=user.id, token_hash=token_digest(token), created_at=now, expires_at=now + SESSION_TTL)
    db.add(session)
    db.commit()
    db.refresh(session)
    return token, session


def resolve_session(db: Session, token: str) -> AuthSession | None:
    session = db.scalar(select(AuthSession).where(AuthSession.token_hash == token_digest(token)))
    if session is None:
        return None
    expires = session.expires_at
    if expires.tzinfo is None:
        expires = expires.replace(tzinfo=timezone.utc)
    if expires <= utc_now():
        db.delete(session)
        db.commit()
        return None
    return session


def revoke_session(db: Session, session: AuthSession) -> None:
    db.delete(session)
    db.commit()
