from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from to_do_list import models


async def get_task_or_404(
        db: AsyncSession, 
        task_id: int,
        relationship: bool = False
        ) -> models.Task:

    result = await db.execute(select(models.Task).where(models.Task.id == task_id))
    task = result.scalars().first()
    
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
            )
    
    if relationship:
        await db.execute(select(models.Task).options(selectinload(models.Task.user)).where(models.Task.id == task_id))
        return task
    
    result = await db.execute(select(models.Task).where(models.Task.id == task_id))
    task = result.scalars().first()

    return task

async def get_user_or_404(
        db: AsyncSession, 
        user_id: int,
        ) -> models.User:
    result = await db.execute(select(models.User).where(models.User.id == user_id))
    user = result.scalars().first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return user