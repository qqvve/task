from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.responses import HTMLResponse, FileResponse
from app.database import Base, engine
from app.users import models as _user_models  # noqa: F401
from app.auth import models as _auth_models  # noqa: F401
from app.tasks import models as _task_models  # noqa: F401
from app.users.router import router as users_router
from app.auth.router import router as auth_router
from app.tasks.router import router as tasks_router


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Taskly API",
    summary="REST API платформы Taskly для персонального управления задачами",
    description=(
        "Учебный проект ИС 24/9-3. Регистрация, сессии Cookie/Bearer, профиль и личные задачи.\n\n"
        "**Авторизация:** передавайте access-токен через `Authorization: Bearer <token>` "
        "или Cookie `access_token`. Если заголовок Authorization присутствует, он имеет приоритет.\n\n"
        "В Swagger нажмите **Authorize** для Bearer-токена. Cookie автоматически сохраняется браузером после входа."
    ),
    version="1.0.0",
    contact={"name": "Учебный проект ИС 24/9-3"},
    lifespan=lifespan,
    swagger_ui_parameters={"displayRequestDuration": True, "filter": True, "persistAuthorization": True},
)

app.include_router(users_router)
app.include_router(auth_router)
app.include_router(tasks_router)


@app.get("/api/health", tags=["Служебное"], summary="Проверка доступности")
def health():
    return {"status": "ok"}


@app.get("/", include_in_schema=False)
def home():
    return FileResponse("app/static/index.html", media_type="text/html")
