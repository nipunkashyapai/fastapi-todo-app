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
from to_do_list.schema import TaskResponse, TaskCreate, TaskUpdatePATCH, TaskUpdatePUT
from to_do_list.utils import get_user_or_404, get_task_or_404
from to_do_list.templating import templates

router = APIRouter(include_in_schema = False)

## get user tasks by user id
@router.get(
        "/{user_id}/tasks",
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