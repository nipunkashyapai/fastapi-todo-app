from typing import Annotated
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status
)
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from to_do_list import models
from to_do_list.database import get_db
from to_do_list.schema import TaskResponse, UserCreate, UserResponse, UserUpdate
from to_do_list.utils import get_user_or_404

router = APIRouter()

### User Related APIs
## create user 
@router.post(
        "",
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
@router.get(
        "/{user_id}",
        response_model = UserResponse
        )
async def get_user_by_id_api(
    user_id: int,
    db: Annotated[AsyncSession, Depends(get_db)]
    ):
    return await get_user_or_404(db, user_id)

# edit user
@router.patch(
        "/{user_id}",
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
@router.delete(
        "/{user_id}",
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

## get tasks for a particular user
@router.get(
        "/{user_id}/tasks",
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

## get all users api
@router.get(
    "",
    response_model = list[UserResponse]
    )
async def get_all_users_api(db: Annotated[AsyncSession, Depends(get_db)]):
    result = await db.execute(select(models.User).options(selectinload(models.User.tasks)))
    users = result.scalars().all()

    if not users:
        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail = "No Users found"
        )

    return users