from sqlalchemy.ext.asyncio import (
    AsyncSession, 
    async_sessionmaker, 
    create_async_engine
    )
from sqlalchemy.orm import DeclarativeBase

DATABASE_URL ="sqlite+aiosqlite:///./list.db"

engine = create_async_engine(
    url = DATABASE_URL,
    echo = True
)

AsyncSessionLocal = async_sessionmaker(
    autoflush = False,
    expire_on_commit = False,
    bind = engine
)

class Base(DeclarativeBase):
    pass

async def get_db():
    async with AsyncSessionLocal() as session:
        yield session