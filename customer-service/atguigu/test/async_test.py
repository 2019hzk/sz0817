import asyncio
import selectors
from asyncio import WindowsSelectorEventLoopPolicy
from sqlalchemy import String, select
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from atguigu.common.event_loop import run_async
from atguigu.common.settings import get_settings

# 1. 创建异步引擎（async异步  sync同步）
engine = create_async_engine(url=get_settings().database_url, echo=False)

# 2. 创建异步session工厂
AsyncSessionFactory = async_sessionmaker(engine,expire_on_commit=True)


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    # 自增主键
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(20))

    def __repr__(self):
        return f"id:{self.id},name:{self.name}"


async def select_demo():
    async with AsyncSessionFactory() as session:
        print("1. 新增")
        user = User(name="张三")
        session.add(user)
        await session.commit()

        print("2. 查询")
        stmt = select(User)
        db_user = (await session.scalars(stmt)).all()  # session.scalars(statement1).all()
        print(f"查询结果: {db_user}")


async def compare_expire_on_commit():
    async with AsyncSessionFactory() as session:
        user_tom = User(name="Tom")
        session.add(user_tom)
        await session.commit()
        try:
            print(
                f"commit 后直接读取属性: user_tom.id = {user_tom.name}")
        except Exception as e:
            print(f"原因：commit 后属性已过期，异步环境禁止隐式发起同步查询！\n   报错详情: {e}")


async def main():
    # 有些功能支持异步 有些功能还是同步(ddl建表同步操作，必须是同步的连接)
    # 1. 初始化建表
    # 同步方式：Base.metadata.create_all(engine) 结论：在异步连接下，不能直接通过Base.metadata.create_all(engine) 进行ddl的建表操作。

    # 异步连接   操作同步建表语句。能够桥接异步连接对同步语句的操作 ：连接对象手上.run_sync()
    # sqlalchemy 提供了一个桥接异步连接操作同步动作的方法：异步连接.run_sync(同步动作)
    # async with  engine.begin() as con:
    #     await con.run_sync(Base.metadata.create_all)

    #
    # # 2. 运行select
    # await select_demo()
    await compare_expire_on_commit()
    #
    # # 3. 关闭引擎
    await engine.dispose()


if __name__ == '__main__':
    run_async(main())







    # 原因：windows平台提供的ProactorEventLoop，和很多第三方的驱动【Psycopg】包都不能兼容
    # 只需要将windows平台提供的ProactorEventLoop对象替换成所有平台操作系统层面()都支持的事件循环对象即可(SelectorEventLoop)。
    # python-sdk中可以获取到所有平台都支持的事件循环对象。 selectors
    # ProactorEventLoop
    # 策略一： 粒度细
    # asyncio.run(main())
    # asyncio.run(main(), loop_factory=lambda :asyncio.SelectorEventLoop(selectors.SelectSelector()))
    #
    # 策略二：粒度大
    # asyncio.set_event_loop_policy(WindowsSelectorEventLoopPolicy())
    # asyncio.run(main())

# commit 成功后，若 expire_on_commit=True
# SQLAlchemy 会把 user_tom 内存里的属性全部清空（标记为过期）
# 当在访问 user_tom.name 时，SQLAlchemy 发现这个属性处于“过期”状态，会自动在后台偷偷发一条SQL去数据库把最新数据重新拉回来填进属性里。
# 同步环境下，这一步是无感
# 异步环境下，因为访问属性 user_tom.name 是普通同步语法（不能写 await），SQLAlchemy 无法在同步属性访问器里隐式执行异步 I/O 查询，所以直接抛出异常
