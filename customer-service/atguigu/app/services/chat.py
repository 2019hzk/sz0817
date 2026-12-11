"""
有状态的组件，用类
无状态的组件，方法
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from atguigu.app.models.enums import ConversationMode
from atguigu.app.models.models import Message, Conversation
from atguigu.app.schemas import ChatMessageRequest
from atguigu.common.utils import get_utcnow


class ChatService:

    def __init__(self, session: AsyncSession):
        self._session = session

    async def process_chat(self,
                           user_id: str,
                           payload: ChatMessageRequest
                           ):
        """
        职责: 处理对话聊天的逻辑(写入数据到对应的表中，无需要返回值)
        :return:
        """
        # 1. 消息去重

        # a) 定义SQL语句
        stmt = select(Message).where(Message.message_id == payload.message_id)

        # b) 执行SQL语句
        message = await self._session.scalar(stmt)

        # c) 判断数据库message表是否存在该条消息
        if message:
            return

        # 2. 确保一定返回一个有效会话
        conversation = await self._get_create_conversation(user_id)

        # 3. 存储用户角色的消息
        # a) 构建Message数据模型实例对象
        message = Message(message_id=payload.message_id,
                          conversation_id=conversation.id,
                          role="USER",
                          message_type=payload.type,
                          content=payload.content
                          )

        # b) 添加,未提交
        self._session.add(message)

        # c) 当前会话有效时间更新
        conversation.last_active_at = get_utcnow()

        # 4. 消息根据会话模型分流
        if conversation.mode == ConversationMode.AI:
            # a) 交给Agent处理
            pass
        else:
            # QUEUED/HUMAN
            # b) 交给人工客服
            pass

        # 5) 统一提交
        await self._session.commit()

    async def _get_create_conversation(self,
                                       user_id: str) -> Conversation:
        """
        职责：返回当前用户有效的会话
        :param user_id:
        :return:
        """
        pass
