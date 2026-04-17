from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.pool import NullPool

DATABASE_URL = "sqlite+aiosqlite:///./agent.db"

engine = create_async_engine(
    DATABASE_URL,
    echo=False,
    poolclass=NullPool,  # Desactiva pooling para SQLite
    future=True
)

SessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
    autocommit=False
)

async def init_db():
    """Inicializa la base de datos crando las tablas"""
    async with engine.begin() as conn:
        from db.models import Base
        await conn.run_sync(Base.metadata.create_all)

async def get_db():
    """Dependencia para obtener sesión de base de datos"""
    async with SessionLocal() as session:
        yield session