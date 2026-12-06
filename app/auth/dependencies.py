from fastapi import Depends, HTTPException, Request
from fastapi.security import APIKeyCookie, HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session
from app.database import get_db
from app.auth.models import AuthSession
from app.auth.service import resolve_session
from app.users.models import User

bearer_scheme = HTTPBearer(
    auto_error=False,
    scheme_name="BearerAuth",
    description="Вставьте access_token из ответа POST /api/auth/login. Один токен действует 24 часа.",
)
cookie_scheme = APIKeyCookie(
    name="access_token",
    auto_error=False,
    scheme_name="CookieAuth",
    description="Альтернативный способ: Cookie access_token устанавливается автоматически при входе.",
)


def get_current_session(
    request: Request,
    db: Session = Depends(get_db),
    bearer: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    cookie_token: str | None = Depends(cookie_scheme),
) -> AuthSession:
    authorization = request.headers.get("Authorization")
    # An explicitly supplied Authorization header always wins, even when malformed.
    if authorization is not None:
        token = bearer.credentials if bearer is not None and bearer.scheme.lower() == "bearer" else None
    else:
        token = cookie_token

    session = resolve_session(db, token) if token else None
    if session is None:
        raise HTTPException(status_code=401, detail="Требуется действующая авторизация", headers={"WWW-Authenticate": "Bearer"})
    return session


def get_current_user(session: AuthSession = Depends(get_current_session), db: Session = Depends(get_db)) -> User:
    user = db.get(User, session.user_id)
    if user is None:
        raise HTTPException(status_code=401, detail="Пользователь не найден", headers={"WWW-Authenticate": "Bearer"})
    return user
