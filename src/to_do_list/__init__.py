from fastapi import (
    FastAPI,
    Request,
    )
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles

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

### API routes
@app.get("/api/tasks")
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