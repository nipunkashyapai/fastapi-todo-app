from fastapi import (
    FastAPI,
    Request,
    HTTPException,
    status,
    Depends
    )
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from to_do_list.schema import (
    TaskResponse, 
    TaskCreate, 
    UserResponse, 
    UserCreate, 
    TaskUpdatePUT, 
    TaskUpdatePATCH,
    UserUpdate
    )
from typing import Annotated
from to_do_list import models
from sqlalchemy import select
from to_do_list.database import Base, engine, get_db
from to_do_list.utils import get_task_or_404, get_user_or_404
from contextlib import asynccontextmanager
from fastapi.exception_handlers import http_exception_handler, request_validation_exception_handler
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

@asynccontextmanager
async def lifespan(_app: FastAPI):

    # create tables on startup
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield

    # dispose engine at shutdown
    await engine.dispose()

app = FastAPI(lifespan = lifespan) # app creation

app.mount(
    "/static",
    StaticFiles(directory = "static"),
    name = "static"
    ) # mounting static files

templates = Jinja2Templates(directory = "templates") # connecting templates

### HTML routes:-
## home/all tasks route
@app.get(
        "/", 
        include_in_schema = False, 
        name = "home"
        )
@app.get(
        "/tasks", 
        include_in_schema = False,
        name = "tasks"
        )
async def get_home(
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db)]):
    result = await db.execute(
        select(models.Task).options(
            selectinload(models.Task.user)
            )
        )

    tasks = result.scalars().all()

    return templates.TemplateResponse(
        request = request,
        name = "home.html",
        context = {
            "tasks": tasks,
            "title": "home"
        }
    )

## about page
@app.get(
        "/about",
        include_in_schema = False,
        name = "about"
        )
def get_about(request: Request):
    return templates.TemplateResponse(
        request = request,
        name = "about.html",
        context = {
            "title" : "About"
        }
    )

## single task page
@app.get(
        "/tasks/{task_id}",
        include_in_schema = False,
        name = "single_task"
        )
async def get_task_by_id(
    request: Request,
    task_id: int,
    db: Annotated[AsyncSession, Depends(get_db)]
    ):
    task = await get_task_or_404(db, task_id, relationship = True)
    title = task.title[:50]
    return templates.TemplateResponse(
        request = request,
        name = "single_task.html",
        context = {
            "task": task,
            "title": title
            }
        )          

## get user tasks by user id
@app.get(
        "/users/{user_id}/tasks",
        include_in_schema = False,
        name = "user_tasks"
        )
async def get_user_task(
    request: Request,
    user_id: int,
    db: Annotated[AsyncSession, Depends(get_db)]
    ):

    user = await get_user_or_404(db, user_id)

    result = await db.execute(select(models.Task).options(selectinload(models.Task.user)).where(models.Task.user_id == user_id))
    tasks = result.scalars().all()
    return templates.TemplateResponse(
        request = request,
        name = "user_post.html",
        context = {
            "title": f"tasks by {user.username}",
            "user": user,
            "tasks": tasks
        }
    )



### API routes

### User Related APIs
## create user 
@app.post(
        "/api/users",
        response_model = UserResponse,
        status_code = status.HTTP_201_CREATED
        )
async def create_user_api(
    user: UserCreate,
    db: Annotated[AsyncSession, Depends(get_db)]
    ):
    result = await db.execute(select(models.User).where(models.User.username == user.username))

    existing_user = result.scalars().first()

    if existing_user:
        raise HTTPException(
            status_code = status.HTTP_400_BAD_REQUEST,
            detail = "username already taken"
        )

    result = await db.execute(select(models.User).where(models.User.email == user.email))

    existing_email = result.scalars().first()

    if existing_email:
        raise HTTPException(
            status_code = status.HTTP_400_BAD_REQUEST,
            detail = "a user already exists with this email"
        )

    new_user = models.User(
        username = user.username,
        email = user.email
    )

    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)

    return new_user


## get user by id
@app.get(
        "/api/users/{user_id}",
        response_model = UserResponse
        )
async def get_user_by_id_api(
    user_id: int,
    db: Annotated[AsyncSession, Depends(get_db)]
    ):
    return await get_user_or_404(db, user_id)

# edit user
@app.patch(
        "/api/users/{user_id}",
        response_model = UserResponse
        )
async def update_user_api(
    user_id: int,
    user_data: UserUpdate,
    db: Annotated[AsyncSession, Depends(get_db)]
    ):
    user = await get_user_or_404(db, user_id)
    user_update = user_data.model_dump(
        exclude_unset = True,
        exclude_none = True
        )

    if user_data.username and user_data.username != user.username:
        result = await db.execute(select(models.User).where(models.User.username == user_data.username))
        username = result.scalars().first()

        if username:
            raise HTTPException(
                status_code = status.HTTP_400_BAD_REQUEST,
                detail = "Username already taken"
            )

    if user_data.email and user_data.email != user.email:
        result = await db.execute(select(models.User).where(models.User.email == user_data.email))
        email = result.scalars().first()
    
        if email:
            raise HTTPException(
                status_code = status.HTTP_400_BAD_REQUEST,
                detail = "Email already taken"
            )


    for field, value in user_update.items():
        setattr(user, field, value)

    await db.commit()
    await db.refresh(user)

    return user

## delete user
@app.delete(
        "/api/users/{user_id}",
        status_code = status.HTTP_204_NO_CONTENT
        )
async def delete_user_api(
    user_id: int,
    db: Annotated[AsyncSession, Depends(get_db)]
    ):
    result = await db.execute(
        select(models.User).options(selectinload(models.User.tasks)).where(models.User.id == user_id))
    user = result.scalars().first()

    if not user:
        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail = "No such user exists"
        )

    await db.delete(user)
    await db.commit()

### Task Related APIs
## get all tasks
@app.get(
        "/api/tasks", 
        response_model = list[TaskResponse]
        )
async def get_tasks_api(db: Annotated[AsyncSession, Depends(get_db)]):
    result = await db.execute(select(models.Task).options(selectinload(models.Task.user)))
    tasks = result.scalars().all()

    return tasks

## return task stats
@app.get("/api/stats")
async def stats_api(db: Annotated[AsyncSession, Depends(get_db)]):
    result = await db.execute(select(models.Task))
    tasks = result.scalars().all()

    total = len(tasks)
    completed = 0
    for task in tasks:
        if task.done:
            completed += 1

    return {
        "total": total,
        "completed": completed,
        "uncompleted": total - completed
    }

## get individual task
@app.get(
        "/api/tasks/{task_id}", 
        response_model = TaskResponse
        )
async def task_by_id_api(
    task_id: int,
    db: Annotated[AsyncSession, Depends(get_db)]
    ):
    return await get_task_or_404(db, task_id, relationship = True)

## create task
@app.post(
        "/api/tasks", 
        response_model = TaskResponse,
        status_code = status.HTTP_201_CREATED
        )
async def create_task_api(
    task: TaskCreate,
    db: Annotated[AsyncSession, Depends(get_db)]
    ):

    await get_user_or_404(db, task.user_id)

    new_task = models.Task(
        title = task.title,
        description = task.description,
        done = task.done,
        user_id = task.user_id
    )

    db.add(new_task)
    await db.commit()
    await db.refresh(new_task, attribute_names = ["user"])

    return new_task

## get tasks for a particular user
@app.get(
        "/api/users/{user_id}/tasks",
        response_model = list[TaskResponse]
        )
async def get_user_task_api(
    user_id: int,
    db: Annotated[AsyncSession, Depends(get_db)]
    ):

    await get_user_or_404(db, user_id)

    result = await db.execute(
        select(models.Task).options(
            selectinload(models.Task.user)
            ).where(models.Task.user_id == user_id)
        )
    tasks = result.scalars().all()
    return tasks

## fully update a task
@app.put(
        "/api/tasks/{task_id}", 
        response_model = TaskResponse
        )
async def update_task_full_api(
    task_id: int,
    task_data: TaskUpdatePUT,
    db: Annotated[AsyncSession, Depends(get_db)]
    ):
    task = await get_task_or_404(db, task_id)
    task.title = task_data.title
    task.description = task_data.description
    task.done = task_data.done

    await db.commit()
    await db.refresh(task, attribute_names = ["user"])

    return task

## partially update a task
@app.patch(
        "/api/tasks/{task_id}",
        response_model = TaskResponse
        )
async def update_task_partially_api(
    task_id: int,
    task_data: TaskUpdatePATCH,
    db: Annotated[AsyncSession, Depends(get_db)]
    ):
    task = await get_task_or_404(db, task_id)
    task_update = task_data.model_dump(
        exclude_unset = True,
        exclude_none = True
        )
    for field, value in task_update.items():
        setattr(task, field, value)

    await db.commit()
    await db.refresh(task, attribute_names = ["user"])

    return task

## delete a task
@app.delete(
        "/api/tasks/{task_id}", 
        status_code = status.HTTP_204_NO_CONTENT
        )
async def delete_task_api(
    db: Annotated[AsyncSession, Depends(get_db)],
    task_id: int
):
    task = await get_task_or_404(db, task_id)
    await db.delete(task)
    await db.commit()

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
