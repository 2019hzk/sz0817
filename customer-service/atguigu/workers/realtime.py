import asyncio
import logging

from redis import RedisError
from watchfiles import awatch

from atguigu.app.services.realtime import RealtimeService
from atguigu.infrastructure.redis_client import redis_client

logging.basicConfig(level=logging.INFO)

logger = logging.getLogger(__name__)
from atguigu.infrastructure.db import session_factory


class RealtimeWorker:

    def __init__(self):
        self._session_factory = session_factory
        self._redis_client = redis_client

    async def start(self):
        logger.info("RealtimeWorker已启动")

        while True:
            claimed_event = await self._claim_process_event()

            if not claimed_event:
                await asyncio.sleep(1)

    async def _claim_process_event(self) -> bool:

        async with self._session_factory() as session:
            # 1. 实例化实时事件服务
            realtime_service = RealtimeService(session)

            # 2. 获取实时事件
            event = await realtime_service.claim_event()

            # 3. 发布

            try:
                await self._redis_client.publish()
            except RedisError as exc:
                logger.error(f"发布者发布事件到Redis通道失败,原因:{exc}")
                return False

            # 4. 标记事件已发布
            await realtime_service.mark_event(event)

            # 5. 返回True
            return True
