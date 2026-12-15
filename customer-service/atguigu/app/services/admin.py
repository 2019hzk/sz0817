from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from fastapi import HTTPException, status

from atguigu.app.models.enums import HandoffStatus, ConversationMode, MessageRole
from atguigu.app.models.models import Handoff, Conversation, Message, RealtimeEvent
from atguigu.app.schemas import ReplyMessageRequest
from atguigu.app.services.realtime import RealtimeService
from atguigu.common.utils import get_uid, get_utcnow


class AdminService:

    def __init__(self, session: AsyncSession):
        self._session = session
        self._realtime_service = RealtimeService(session)

    def create_handoff(self, conversation: Conversation, summary: str):
        handoff = Handoff(
            conversation_id=conversation.id,
            user_id=conversation.user_id,
            summary=summary,
            status=HandoffStatus.WAITING
        )

        self._session.add(handoff)

    async def resolve_reply(self, handoff_id: str):
        """
        职责： 客服结束对话
        1. 修改工单状态
        2. 修改会话模式
        3. 保存消息和实时事件（用户、结束语）
        """

        # 1. 查询工单以及会话
        handoff, conversation = await  self._get_handoff_and_conversation(handoff_id)

        # 2. 修改
        # a) 修改工单状态
        handoff.status = HandoffStatus.RESOLVED
        # b) 修改会话模式(切回AI)
        conversation.mode = ConversationMode.AI

        # 3. 保存
        self._save_human_reply(conversation, reply_content="人工客服已结束服务，后续将由 AI 客服继续为您服务")

        # 4. 提交
        await self._session.commit()

    async def reply_messages(self, handoff_id: str, payload: ReplyMessageRequest):
        """
        职责：客服回复用户
        """

        # 1. 查询会话
        _, conversation = await self._get_handoff_and_conversation(handoff_id)

        # 2. 保存
        self._save_human_reply(conversation, reply_content=payload.text)

        # 3. 提交
        await self._session.commit()

    async def accept_handoff(self, handoff_id: str, staff_id: str):
        """
        职责： 接收工单
        1.校验工单是否被别的客服接入过
        2.状态协同(工单状态修改为ACTIVE/会话模式切换为HUMAN)
        3.给用户端发送实时事件，让用户能够看到客服接入时刻
        """
        # 1. 查询工单、会话对象
        handoff, conversation = await self._get_handoff_and_conversation(handoff_id)

        # 2. 判断是否被别的客服接入过
        if handoff.status == HandoffStatus.ACTIVE:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="该工单已经被客服接入过")

        # 3. 修改工单状态以及会话模式
        # a) 更新工单的状态
        handoff.status = HandoffStatus.ACTIVE
        # b) 更新工单对应的客服ID
        handoff.staff_id = staff_id
        # c) 更新工单对应的会话模式
        conversation.mode = ConversationMode.HUMAN

        # 4. 保存回复
        self._save_human_reply(conversation, reply_content=f"人工客服{staff_id}已接入")

        # 5. 提交
        await self._session.commit()

    async def get_handoff_messages(self, handoff_id: str) -> dict[str, Any]:
        """
        职责：查询工单对应的会话下的所有消息
        """

        stmt = select(Message).join(Handoff, Handoff.conversation_id == Message.conversation_id).where(
            Handoff.id == handoff_id
        ).order_by(Message.created_at)

        messages = (await self._session.scalars(stmt)).all()

        return {"messages": messages}

    async def get_handoffs(self) -> list[Handoff]:
        """
        职责： 查询所有用户对应的活跃状态（非RESOLVED）的工单列表
        """

        stmt = select(Handoff).where(
            Handoff.status.in_([HandoffStatus.WAITING, HandoffStatus.ACTIVE])
        ).order_by(Handoff.created_at)

        handoff = (await  self._session.scalars(stmt)).all()

        return list(handoff)

    async def _get_handoff_and_conversation(self, handoff_id: str) -> tuple[Handoff, Conversation]:
        """
        职责：根据工单ID 查询工单对象以及会话对象
        """

        # 1. 工单对象
        handoff = await self._session.scalar(select(Handoff).where(Handoff.id == handoff_id).with_for_update())

        # 2. 会话对象
        conversation = await self._session.scalar(
            select(Conversation).where(Conversation.id == handoff.conversation_id).with_for_update())

        # 3. 返回对象
        return handoff, conversation

    def _save_human_reply(self, conversation: Conversation,
                          *,
                          reply_content: str):
        """
        职责：
        1. 保存客服接入工单【引导语】、回复【客服回复内容】、结束工单(结束语)的消息到messages表
        2. 保存实时事件realtime_events表
        """

        message = Message(
            message_id=get_uid("msg"),
            conversation_id=conversation.id,
            role=MessageRole.HUMAN,
            message_type="text",
            content={"text": reply_content}
        )

        self._session.add(message)

        conversation.last_active_at = get_utcnow()

        self._realtime_service.add_event(message, conversation, notify_user=True)

    async def get_metrics(self) -> dict[str, Any]:
        """
        职责：查询四类指标的总数
        会话类指标
        工单类型指标
        """

        return {
            "conversations": await self._get_count(Conversation.id),
            "handoffs": await self._get_count(Handoff.id),
            "queued":await  self._get_count(Conversation.id, Conversation.mode == ConversationMode.QUEUED),
            "human": await self._get_count(Conversation.id, Conversation.mode == ConversationMode.HUMAN)
        }

    async def _get_count(self, col: Any, *condition_expr: Any) -> int:
        return await self._session.scalar(select(func.count(col)).where(*condition_expr))
