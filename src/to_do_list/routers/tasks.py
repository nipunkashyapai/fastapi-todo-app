from typing import Annotated
from fastapi import (
    APIRouter,
    Depends,
    status
)
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from to_do_list import models
from to_do_list.database import get_db
from to_do_list.schema import TaskResponse, TaskCreate, TaskUpdatePATCH, TaskUpdatePUT
from to_do_list.utils import get_user_or_404, get_task_or_404

router = APIRouter()

### Task Related APIs
## get all tasks
@router.get(
        "", 
        response_model = list[TaskResponse]
        )
async def get_tasks_api(db: Annotated[AsyncSession, Depends(get_db)]):
    result = await db.execute(select(models.Task).options(selectinload(models.Task.user)))
    tasks = result.scalars().all()

    return tasks

## return task stats
@router.get("/stats")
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
@router.get(
        "/{task_id}", 
        response_model = TaskResponse
        )
async def task_by_id_api(
    task_id: int,
    db: Annotated[AsyncSession, Depends(get_db)]
    ):
    return await get_task_or_404(db, task_id, relationship = True)

## create task
@router.post(
        "", 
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

## fully update a task
@router.put(
        "/{task_id}", 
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
@router.patch(
        "/{task_id}",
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
@router.delete(
        "/{task_id}", 
        status_code = status.HTTP_204_NO_CONTENT
        )
async def delete_task_api(
    db: Annotated[AsyncSession, Depends(get_db)],
    task_id: int
):
    task = await get_task_or_404(db, task_id)
    await db.delete(task)
    await db.commit()