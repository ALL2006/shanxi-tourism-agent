"""
数据库连接配置
支持SQLite（开发）和PostgreSQL（生产）
"""
import os
from pathlib import Path
from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.pool import NullPool

from app.database.models import Base
from app.config.settings import settings

# 数据库目录
DB_DIR = Path(__file__).parent.parent.parent / "data" / "database"
DB_DIR.mkdir(parents=True, exist_ok=True)

# 默认SQLite数据库路径
DEFAULT_SQLITE_DB = DB_DIR / "shanxi_tourism.db"


def get_database_url() -> str:
    """
    获取数据库连接URL

    优先级：
    1. 环境变量 DATABASE_URL
    2. settings.DATABASE_URL
    3. 默认SQLite
    """
    # 检查环境变量
    db_url = os.getenv("DATABASE_URL")

    # 检查settings
    if not db_url and settings.DATABASE_URL:
        db_url = settings.DATABASE_URL

    # 默认使用SQLite
    if not db_url:
        db_url = f"sqlite+aiosqlite:///{DEFAULT_SQLITE_DB}"

    return db_url


# 创建异步引擎
engine = create_async_engine(
    get_database_url(),
    echo=False,  # 设置为True可看到SQL日志
    pool_pre_ping=True,
    poolclass=NullPool if "sqlite" in get_database_url() else None,
)

# 创建会话工厂
async_session_maker = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    获取数据库会话（依赖注入）

    Usage:
        @router.get("/some-endpoint")
        async def endpoint(db: AsyncSession = Depends(get_db)):
            ...
    """
    async with async_session_maker() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def init_database():
    """
    初始化数据库
    创建所有表
    """
    async with engine.begin() as conn:
        # 导入所有模型
        from app.database.models import Session, Message, User, KnowledgeDocument, InteractionLog, Feedback

        # 创建所有表
        await conn.run_sync(Base.metadata.create_all)

    print(f"Database initialized at: {get_database_url()}")


async def close_database():
    """关闭数据库连接"""
    await engine.dispose()
    print("Database connection closed")


# 数据库工具函数


async def reset_database():
    """
    重置数据库（删除所有表并重新创建）

    ⚠️ 警告：此操作不可逆！
    """
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)

    print("Database has been reset")
