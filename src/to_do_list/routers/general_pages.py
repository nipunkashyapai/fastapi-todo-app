from fastapi import APIRouter, Request
from to_do_list.templating import templates
from typing import Annotated
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import Depends
from to_do_list.database import get_db
from sqlalchemy import select
from to_do_list import models
from sqlalchemy.orm import selectinload

router = APIRouter(
    include_in_schema = False
)


### HTML routes:-
## home
@router.get("/", 
        name = "home"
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
@router.get(
        "/about",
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