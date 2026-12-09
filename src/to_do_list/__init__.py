from fastapi import (
    FastAPI,
    Request,
    HTTPException,
    status
    )
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
from to_do_list.schema import TaskResponse, TaskCreate

tasks:list[dict] = [
    {
        "id": 1,
        "title": "Complete Corey Schafer FastAPI playlist",
        "description": "I am learning backend development from Corey Schafer",
        "done": False
    },
    {
        "id": 2,
        "title": "Complete SQL from free code camp",
        "description": "I have to complete SQL for webdev too",
        "done": False
    },
    {
        "id": 3,
        "title": "Complete DSA Amit sir lectures",
        "decription": "I am doing DSA for GATE CSE",
        "done": False
    },
    {
        "id": 4,
        "title": "Complete DSA striver lectures",
        "decription": "For technical rounds, I am doing DSA from Striver",
        "done": False
    }
]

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
def get_home(request: Request):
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
def get_task(
    request: Request,
    task_id: int
    ):
    for task in tasks:
        if (task["id"] == task_id):
            title = task["title"][:50]
            return templates.TemplateResponse(
                request = request,
                name = "single_task.html",
                context = {
                    "task": task,
                    "title": title
                }
            )

    raise HTTPException(
        status_code = status.HTTP_404_NOT_FOUND,
        detail = "Task not found"
    )



### API routes
@app.get(
        "/api/tasks", 
        response_model = list[TaskResponse]
        )
def get_tasks_api():
    return tasks

@app.get("/api/stats")
def api_stats():
    total = len(tasks)
    completed = 0
    for task in tasks:
        if task["done"]:
            completed += 1

    return {
        "Total": total,
        "Completed": completed,
        "Uncompleted": total - completed
    }

@app.get(
        "/api/tasks/{task_id}", 
        response_model = TaskResponse
        )
def api_task_by_id(task_id: int):
    for task in tasks:
        if task["id"] == task_id:
            return task

    raise HTTPException(
        status_code = status.HTTP_404_NOT_FOUND,
        detail = "Task not found"
    )

@app.post(
        "/api/tasks", 
        response_model = TaskResponse,
        status_code = status.HTTP_201_CREATED
        )
def create_task_api(task: TaskCreate):
    new_id = max(t["id"] for t in tasks) + 1 if tasks else 1
    new_task = {
        "id": new_id,
        "title": task.title,
        "description": task.description,
        "done": task.done
    }
    tasks.append(new_task)

    return new_task

@app.exception_handler(StarletteHTTPException)
def http_exception_handler(
    request: Request, 
    exception: StarletteHTTPException
    ):
    message = (exception.detail if exception.detail else "An error occured. Please check your request again.")

    if request.url.path.startswith("/api"):
        return JSONResponse(
            status_code = status.HTTP_400_BAD_REQUEST,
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
                "title": exception.errors(),
                "message": "Invalid request. Please check input and try again",
                "status_code": 422
            }
        )

