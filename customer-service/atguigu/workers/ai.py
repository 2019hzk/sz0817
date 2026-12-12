import asyncio
import logging

from atguigu.common.settings import get_settings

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

    async def _claim_process_turn(self):
        """

        :return:
        """


        pass

