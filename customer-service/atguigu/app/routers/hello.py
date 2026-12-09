from fastapi import APIRouter
from sqlalchemy import text

from atguigu.infrastructure.db import session_factory

router = APIRouter(tags=["测试使用后"])


@router.get("/hello")
async def hello_test():
    return "hello world"


@router.get("/get_db")
async def get_db():
    # 1. 查询数据库（数据库是否可用）
    async with session_factory() as session:
        result = await session.execute(text("select 1"))  # cursorResult
        print(result.scalar())
