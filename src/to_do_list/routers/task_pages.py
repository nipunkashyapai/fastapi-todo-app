from typing import Annotated
from fastapi import (
    APIRouter,
    Depends,
    Request
)
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from to_do_list import models
from to_do_list.database import get_db
from to_do_list.utils import get_task_or_404
from to_do_list.templating import templates

router = APIRouter(include_in_schema = False)

## single task page
@router.get(
        "/{task_id}",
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

@router.get(
        "",
        name = "tasks"
        )
async def get_tasks_page(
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