from fastapi import APIRouter, Depends, Request, Response
from sqlalchemy.orm import Session
from app.database import get_db
from app.auth.schemas import LoginRequest, TokenResponse
from app.auth.service import authenticate, revoke_session
from app.auth.dependencies import get_current_session
from app.auth.models import AuthSession

router = APIRouter(prefix="/api/auth", tags=["Авторизация"])


@router.post("/login", response_model=TokenResponse, summary="Вход в систему")
def login(data: LoginRequest, request: Request, response: Response, db: Session = Depends(get_db)):
    token, _session = authenticate(db, data.username, data.password)
    response.set_cookie(
        key="access_token", value=token, max_age=86400, httponly=True,
        samesite="lax", path="/", secure=request.url.scheme == "https",
    )
    return TokenResponse(access_token=token)


@router.post("/logout", status_code=204, response_class=Response, summary="Выход из системы")
def logout(request: Request, response: Response, db: Session = Depends(get_db), session: AuthSession = Depends(get_current_session)):
    revoke_session(db, session)
    response.delete_cookie(key="access_token", path="/", httponly=True, samesite="lax", secure=request.url.scheme == "https")
    response.status_code = 204
    return response
