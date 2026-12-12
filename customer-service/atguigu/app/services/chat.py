"""
有状态的组件，用类
无状态的组件，方法
"""
from datetime import timedelta
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select,func

from atguigu.app.models.enums import ConversationMode, TurnStatus, MessageRole
from atguigu.app.models.models import Message, Conversation, ConversationTurn
from atguigu.app.schemas import ChatMessageRequest
from atguigu.app.services.realtime import RealtimeService
from atguigu.common.utils import get_utcnow, get_uid
from atguigu.common.settings import get_settings


class ChatService:

    def __init__(self, session: AsyncSession):
        self._session = session
        self._settings = get_settings()
        self.realtime_service = RealtimeService(session)

    async def get_chat_history(self, user_id: str) -> dict[str, Any]:
        """
        职责：返回全量历史消息以及恢复当前的会话模式
        {
         "conversation_id":str 当前用户活跃的会话ID
         "conversation_mode": str 当前用户活跃会话的模式（恢复当前的会话模式）
         "messages":[] 当前用户所有会话下的消息    (返回全量历史消息)
        }
        :return:
        """
        # 1. 查询当前用户的全量历史消息（有效会话下的消息、关闭会话下的消息）
        stmt = select(Message).join(Conversation, Message.conversation_id == Conversation.id).where(
            Conversation.user_id == user_id,
        ).order_by(Message.id)

        # 2. 执行SQL语句(当前用户所有会话的消息)
        messages = (await self._session.scalars(stmt)).all()

        # 3. 获取用户当前的活跃会话
        current_conversation = await self._get_create_conversation(user_id)

        await self._session.commit()

        # 4. 返回
        return {
            "conversation_id": current_conversation.id,
            "conversation_mode": current_conversation.mode,
            "messages": [
                {
                    "conversation_id": message.conversation_id,
                    "role": message.role,
                    "content": message.content
                }
                for message in messages
            ]

        }

    async def process_chat(self,
                           user_id: str,
                           payload: ChatMessageRequest
                           ):
        """
        职责: 处理对话聊天的逻辑(写入数据到对应的表中，无需要返回值) 只做写操作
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
            # a) 像轮次表中插入轮次状态是初始COLLECTING轮次的记录
            await self._create_turn(conversation)
        else:
            # QUEUED/HUMAN
            # b) 交给人工客服 （像realtime_events插入一条事件）
            self.realtime_service.add_event(message, conversation, notify_staff=True)

        # 5) 统一提交
        await self._session.commit()

    async def _get_create_conversation(self,
                                       user_id: str) -> Conversation:
        """
        职责：返回当前用户有效的会话（校验会话是否有效，如果有效可以直接返回，如果无效，关闭然后再创建有效会话，最后返回）
        :param user_id:
        :return:
        """

        # 1. 查询当前用户有效的会话
        # a) 定义SQL语句
        stmt = select(Conversation).where(
            Conversation.user_id == user_id,
            Conversation.mode != ConversationMode.CLOSED
        )

        # b) 执行SQL语句
        conversation = await  self._session.scalar(stmt)

        # 2. 判断是否查询到了
        if conversation:
            timeout = timedelta(minutes=self._settings.conversation_idle_timeout_minutes)
            # 2.1) 会话模式AI 且当前会话已经过期了
            if conversation.mode == ConversationMode.AI and get_utcnow() - conversation.last_active_at >= timeout:
                # a) 将该会话修改为关闭模式
                conversation.mode = ConversationMode.CLOSED
            # 2.2) 会话模式不是AI （而是QUEUED或者HUMAN）或者是AI 模式但是当前仍然没有过期，有效
            else:
                return conversation

        # 2.3) 创建一个新的有效会话
        conversation = Conversation(id=get_uid("conv"), user_id=user_id, mode=ConversationMode.AI)

        # 3. 加入
        self._session.add(conversation)
        # 4. 返回
        return conversation

    async def _create_turn(self, conversation: Conversation) -> ConversationTurn:
        """
        职责： 创建会话轮次（复用或者创建）
        :param conversation:
        :return:
        """

        # 1. 查询初始状态的轮次
        # a) 定义SQL语句
        stmt = select(ConversationTurn).where(
            ConversationTurn.conversation_id == conversation.id,
            ConversationTurn.status == TurnStatus.COLLECTING,
        )

        # b) 查询SQL语句
        turn = await  self._session.scalar(stmt)

        # 2. 不存在初始状态的轮次
        if turn is None:
            # a) 创建轮次指定的时间窗口
            turn = ConversationTurn(conversation_id=conversation.id,
                                    status=TurnStatus.COLLECTING,
                                    collect_until=get_utcnow() + timedelta(
                                        milliseconds=self._settings.message_merge_delay_ms)
                                    )

            self._session.add(turn)

        return turn

    async def claim_turn_build_payload(self) -> tuple[ConversationTurn, dict[str, Any], str] | None:
        """
        职责：领取轮次,并且构建二阶段的载荷数据
        返回值：1. 领取到的轮次，2.构建二阶段调用ai-service需要的载荷数据 3. 返回user_id
        :return:
        """

        # 1. 领取轮次
        stmt = select(ConversationTurn).where(
            ConversationTurn.status == TurnStatus.COLLECTING,
            ConversationTurn.collect_until <= get_utcnow()
        ).order_by(ConversationTurn.created_at)

        claimed_turn = await  self._session.scalar(stmt)

        if claimed_turn is None:
            return None

        # 2. 查询会话
        conversation = await self._session.scalar(
            select(Conversation).where(Conversation.id == claimed_turn.conversation_id))

        # 3. 修改轮次的信息（轮次状态修改为Running）
        claimed_turn.status = TurnStatus.RUNNING
        claimed_turn.attempts += 1
        claimed_turn.snapshot_message_id = await self._get_latest_user_message_id(str(conversation.id))  # 作用1：为当前轮次固定消息充当边界条件 作用2：充当插话校验的条件

        # 3. 固定轮次的消息和历史消息（载荷数据）

        # 4. 提交

        # 5. 返回

    async def _get_latest_user_message_id(self, conversation_id: str) -> int:
        """
        职责：返回当前轮次对应会话下最新用户角色的消息ID
        :param conversation_id:
        :return:
        """
        stmt = select(func.max(Message.id)).where(
            Message.conversation_id == conversation_id,
            Message.role== MessageRole.USER,
        )

        return await self._session.scalar(stmt)
