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
from fastapi.responses import JSONResponse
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
from sqlalchemy.orm import Session
from to_do_list.database import Base, engine, get_db
from to_do_list.utils import get_task_or_404, get_user_or_404

Base.metadata.create_all(bind = engine)

app = FastAPI()

app.mount(
    "/static",
    StaticFiles(directory = "static"),
    name = "static"
    )

templates = Jinja2Templates(directory = "templates")

### HTML routes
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
def get_home(
    request: Request,
    db: Annotated[Session, Depends(get_db)]):
    result = db.execute(select(models.Task))

    tasks = result.scalars().all()

    return templates.TemplateResponse(
        request = request,
        name = "home.html",
        context = {
            "tasks": tasks,
            "title": "home"
        }
    )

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

@app.get(
        "/tasks/{task_id}",
        include_in_schema = False,
        name = "single_task"
        )
def get_task_by_id(
    request: Request,
    task_id: int,
    db: Annotated[Session, Depends(get_db)]
    ):
    task = get_task_or_404(db, task_id)
    title = task.title[:50]
    return templates.TemplateResponse(
        request = request,
        name = "single_task.html",
        context = {
            "task": task,
            "title": title
            }
        )          

@app.get(
        "/users/{user_id}/tasks",
        include_in_schema = False,
        name = "user_tasks"
        )
def get_user_task(
    request: Request,
    user_id: int,
    db: Annotated[Session, Depends(get_db)]
    ):

    user = get_user_or_404(db, user_id)

    result = db.execute(select(models.Task).where(models.Task.user_id == user_id))
    tasks = result.scalars().all()
    return templates.TemplateResponse(
        request = request,
        name = "user_post.html",
        context = {
            "title": f"tasks by {user_id}",
            "user": user,
            "tasks": tasks
        }
    )



### API routes

### User Related APIs
@app.post(
        "/api/users",
        response_model = UserResponse,
        status_code = status.HTTP_201_CREATED
        )
def create_user_api(
    user: UserCreate,
    db: Annotated[Session, Depends(get_db)]
    ):
    result = db.execute(select(models.User).where(models.User.username == user.username))

    existing_user = result.scalars().first()

    if existing_user:
        raise HTTPException(
            status_code = status.HTTP_400_BAD_REQUEST,
            detail = "username already taken"
        )

    result = db.execute(select(models.User).where(models.User.email == user.email))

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
    db.commit()
    db.refresh(new_user)

    return new_user

@app.get(
        "/api/users/{user_id}",
        response_model = UserResponse
        )
def get_user_by_id_api(
    user_id: int,
    db: Annotated[Session, Depends(get_db)]
    ):
    return get_user_or_404(db, user_id)

@app.patch(
        "/api/users/{user_id}",
        response_model = UserResponse
        )
def update_user_api(
    user_id: int,
    user_data: UserUpdate,
    db: Annotated[Session, Depends(get_db)]
    ):
    user = get_user_or_404(db, user_id)
    user_update = user_data.model_dump(
        exclude_unset = True,
        exclude_none = True
        )

    if user_update.username and user_update.username != user.username:
        result = db.execute(select(models.User).where(models.User.username == user_update.username))
        username = result.scalars().first()

        if not username:
            raise HTTPException(
                status_code = status.HTTP_400_BAD_REQUEST,
                detail = "Username already taken"
            )

    if user_update.email and user_update.email != user.email:
        result = db.execute(select(models.User).where(models.User.email == user_update.email))
        email = result.scalars().first()
    
        if not email:
            raise HTTPException(
                status_code = status.HTTP_400_BAD_REQUEST,
                detail = "Username already taken"
            )


    for field, value in user_update.items():
        setattr(user, field, value)

    db.commit()
    db.refresh(user)

    return user


@app.delete(
        "/api/users/{user_id}",
        status_code = status.HTTP_204_NO_CONTENT
        )
def delete_user_api(
    user_id: int,
    db: Annotated[Session, Depends(get_db)]
    ):
    user = get_user_or_404(db, user_id)

    db.delete(user)
    db.commit()

### Task Related APIs

@app.get(
        "/api/tasks", 
        response_model = list[TaskResponse]
        )
def get_tasks_api(db: Annotated[Session, Depends(get_db)]):
    result = db.execute(select(models.Task))
    tasks = result.scalars().all()

    return tasks

@app.get("/api/stats")
def api_stats(db: Annotated[Session, Depends(get_db)]):
    result = db.execute(select(models.Task))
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

@app.get(
        "/api/tasks/{task_id}", 
        response_model = TaskResponse
        )
def api_task_by_id(
    task_id: int,
    db: Annotated[Session, Depends(get_db)]
    ):
    return get_task_or_404(db, task_id)

@app.post(
        "/api/tasks", 
        response_model = TaskResponse,
        status_code = status.HTTP_201_CREATED
        )
def create_task_api(
    task: TaskCreate,
    db: Annotated[Session, Depends(get_db)]
    ):

    get_user_or_404(db, task.user_id)

    new_task = models.Task(
        title = task.title,
        description = task.description,
        done = task.done,
        user_id = task.user_id
    )

    db.add(new_task)
    db.commit()
    db.refresh(new_task)

    return new_task

@app.get(
        "/api/users/{user_id}/tasks",
        response_model = list[TaskResponse]
        )
def get_user_task_api(
    user_id: int,
    db: Annotated[Session, Depends(get_db)]
    ):

    get_user_or_404(db, user_id)

    result = db.execute(select(models.Task).where(models.Task.user_id == user_id))
    tasks = result.scalars().all()
    return tasks

@app.put(
        "/api/tasks/{task_id}", 
        response_model = TaskResponse
        )
def update_task_full_api(
    task_id: int,
    task_data: TaskUpdatePUT,
    db: Annotated[Session, Depends(get_db)]
    ):
    task = get_task_or_404(db, task_id)
    task.title = task_data.title
    task.description = task_data.description
    task.done = task_data.done

    db.commit()
    db.refresh(task)

    return task

@app.patch(
        "/api/tasks/{task_id}",
        response_model = TaskResponse
        )
def update_task_partially_api(
    task_id: int,
    task_data: TaskUpdatePATCH,
    db: Annotated[Session, Depends(get_db)]
    ):
    task = get_task_or_404(db, task_id)

    task_update = task_data.model_dump(
        exclude_unset = True,
        exclude_none = True
        )
    for field, value in task_update.items():
        setattr(task, field, value)

    db.commit()
    db.refresh(task)

    return task

@app.delete(
        "/api/tasks/{task_id}", 
        status_code = status.HTTP_204_NO_CONTENT
        )
def delete_task_api(
    db: Annotated[Session, Depends(get_db)],
    task_id: int
):
    task = get_task_or_404(db, task_id)
    db.delete(task)
    db.commit()

@app.exception_handler(StarletteHTTPException)
def http_exception_handler(
    request: Request, 
    exception: StarletteHTTPException
    ):
    message = (exception.detail if exception.detail else "An error occured. Please check your request again.")

    if request.url.path.startswith("/api"):
        return JSONResponse(
            status_code = exception.status_code,
            content = {
                "detail": message
            }
        )

    else:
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
def validation_exception_handler(
    request: Request,
    exception: RequestValidationError
    ):
    if request.url.path.startswith("/api"):
        return JSONResponse(
            content = {
                "detail": exception.errors()
            },
            status_code = status.HTTP_422_UNPROCESSABLE_CONTENT
        )

    else:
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
