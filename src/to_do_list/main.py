from fastapi import (
    FastAPI,
    Request,
    status
    )
from fastapi.staticfiles import StaticFiles
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from to_do_list.database import Base, engine
from contextlib import asynccontextmanager
from fastapi.exception_handlers import http_exception_handler, request_validation_exception_handler
from to_do_list.routers import tasks, users, task_pages, user_pages, general_pages
from to_do_list.templating import templates
from pathlib import Path

@asynccontextmanager
async def lifespan(_app: FastAPI):

    # create tables on startup
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield

    # dispose engine at shutdown
    await engine.dispose()

app = FastAPI(lifespan = lifespan) # app creation

## user registration route
@app.get(
        "/register",
        name = "register_user",
        include_in_schema = False
        )
def register_page(request: Request):
    return templates.TemplateResponse(
        request = request,
        name = "register.html",
        context = {"title": "Register"}
    )

## user login route
@app.get(
        "/login",
        name = "login_user",
        include_in_schema = False
        )
def login_page(request: Request):
    return templates.TemplateResponse(
        request = request,
        name = "login.html",
        context = {"title": "Login"}
    )


BASE_DIR = Path(__file__).resolve().parent

app.mount(
    "/static",
    StaticFiles(directory = BASE_DIR / "static"),
    name = "static"
    ) # mounting static files

app.include_router(
    router = users.router,
    prefix = "/api/users",
    tags = ["users"]
)
app.include_router(
    router = tasks.router,
    prefix = "/api/tasks",
    tags = ["tasks"]
)
app.include_router(
    router = task_pages.router,
    prefix = "/tasks"
)
app.include_router(
    router = user_pages.router,
    prefix = "/users"
)
app.include_router(router = general_pages.router)    

### Exception Handlers
## HTTP exception handler
@app.exception_handler(StarletteHTTPException)
async def general_http_exception_handler(
    request: Request, 
    exception: StarletteHTTPException
    ):

    if request.url.path.startswith("/api"):
        return await http_exception_handler(
            request = request,
            exc = exception,
        )

    message = (exception.detail if exception.detail else "An error occured. Please check your request again.")
    return templates.TemplateResponse(
        request = request,
        name = "error.html",
        context = {
            "title": exception.status_code,
            "message": message,
            "status_code": exception.status_code
        },
        status_code = exception.status_code
    )

## Request validation error
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exception: RequestValidationError
    ):
    if request.url.path.startswith("/api"):
        return await request_validation_exception_handler(
            request = request,
            exc = exception
        )

    return templates.TemplateResponse(
        request = request,
        name = "error.html",
        context = {
            "title": "422_UNPROCESSABLE_CONTENT",
            "message": "Invalid request. Please check input and try again",
            "status_code": 422
        },
        status_code = status.HTTP_422_UNPROCESSABLE_CONTENT
    )
