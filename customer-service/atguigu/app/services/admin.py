from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from atguigu.app.models.enums import HandoffStatus
from atguigu.app.models.models import Handoff, Conversation


class AdminService:

    def __init__(self, session: AsyncSession):
        self._session = session

    def create_handoff(self, conversation: Conversation, summary: str):
        handoff = Handoff(
            conversation_id=conversation.id,
            user_id=conversation.user_id,
            summary=summary,
            status=HandoffStatus.WAITING
        )

        self._session.add(handoff)

    async def get_handoffs(self) -> list[Handoff]:
        """
        职责： 查询所有用户对应的活跃状态（非RESOLVED）的工单列表
        """

        stmt = select(Handoff).where(
            Handoff.status.in_([HandoffStatus.WAITING, HandoffStatus.ACTIVE])
        ).order_by(Handoff.created_at)

        handoff = (await  self._session.scalars(stmt)).all()

        return list(handoff)
