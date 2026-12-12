from sqlalchemy.ext.asyncio import ( 
    async_sessionmaker, 
    create_async_engine
    )
from sqlalchemy.orm import DeclarativeBase
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

DATABASE_URL = f"sqlite+aiosqlite:///{ BASE_DIR / 'list.db'}"

engine = create_async_engine(
    url = DATABASE_URL,
    echo = True # turn it off during production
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