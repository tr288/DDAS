# backend/app/database.py

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from .config import settings
from .models import Base


# ============================================================
# DATABASE — PostgreSQL (default) or SQLite via DATABASE_URL
# ============================================================
# Set in backend/.env, e.g.:
#   DATABASE_URL=postgresql+asyncpg://postgres:1@localhost:5432/DDAS
# ============================================================

DATABASE_URL = settings.database_url

_engine_kwargs: dict = {"echo": False}
if DATABASE_URL.startswith("sqlite"):
    _engine_kwargs["connect_args"] = {"check_same_thread": False}

engine = create_async_engine(DATABASE_URL, **_engine_kwargs)


# ============================================================
# ASYNC SESSION FACTORY
# ============================================================

SessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
    autocommit=False,
)


# ============================================================
# FASTAPI DATABASE DEPENDENCY  (used by all routers)
# ============================================================

async def get_session():
    async with SessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()


# ============================================================
# BACKWARD-COMPATIBILITY ALIAS
# ============================================================

async def get_db():
    async with SessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()


# ============================================================
# INITIALIZE TABLES  (called from lifespan in main.py)
# ============================================================

async def init_db():
    """Create missing tables without dropping or deleting rows."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


# ============================================================
# DISPOSE ENGINE  (called on shutdown)
# ============================================================

async def close_db():
    await engine.dispose()
