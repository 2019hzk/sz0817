"""
uvicorn web服务的启动入口

1. 定义FastAPI
2. 定义路由
3. 启动web服务

"""
import uvicorn

from atguigu.common.event_loop import run_async
from atguigu.common.settings import get_settings


async def start_async_uvicorn():
    """
    用异步方式启动uvicorn即可
    :return:
    """
    # 1. 从uvicorn获取Server对象
    server = uvicorn.Server(config=uvicorn.Config(
        app="atguigu.app.app:app",
        host=settings.api_host,
        port=settings.api_port,
        loop="none"  # 一定不会用默认的事件循环对象，用外部自定义的
    ))

    # 2. 异步方式启动 uvicorn
    await server.serve()


if __name__ == '__main__':
    settings = get_settings()

    run_async(start_async_uvicorn())
