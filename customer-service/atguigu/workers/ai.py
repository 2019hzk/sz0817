import asyncio
import logging

from atguigu.app.services.chat import ChatService
from atguigu.common.settings import get_settings
from atguigu.infrastructure.db import session_factory

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AIWorker:

    async def start(self):
        logger.info("AI Worker已经启动")

        # 轮询
        while True:
            claimed_turn = await self._claim_process_turn()
            if not claimed_turn:
                await asyncio.sleep(get_settings().ai_worker_poll_interval_ms / 1000)

    async def _claim_process_turn(self) -> bool:

        """
        职责： 领取轮次并且处理领取到的轮次
        1. 领取轮次
        1.1 领不到，直接返回False
        1.2 领导了，处理，返回True
        :return:
        """
        async  with session_factory() as session:
            # 1. 实例化ChatService组件
            chat_service = ChatService(session)

            # 2. 领取轮次
            claimed_turn = await chat_service.claim_turn_build_payload()
            if claimed_turn is None:
                return False

            # 3. 调用ai_service
            ai_result, error = await self._call_ai_service()

            # 4. 结算轮次入库
            await chat_service.finish_turn()

            # 5. 返回
            return True
