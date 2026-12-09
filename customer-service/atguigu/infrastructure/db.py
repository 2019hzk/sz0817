from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from atguigu.common.settings import get_settings

# 1. 创建异步引擎(管理数据库连接以及数据库方言)
engine = create_async_engine(url=get_settings().database_url, echo=False)

# 2. 创建异步session工厂
session_factory = async_sessionmaker(engine, expire_on_commit=False)


# 3. 从session工厂中获取session


async def get_async_session() -> AsyncGenerator[AsyncSession]:
    async  with session_factory() as session:
        yield session
