from typing import Any

from fastapi import APIRouter, status
from atguigu.app.dependencies import AdminServiceDep, StaffRoleDep, AdminRoleDep
from atguigu.app.schemas import ReplyMessageRequest

router = APIRouter(prefix="/api/v1", tags=["管理员以及客服工作台对应的路由"])


@router.get("/handoffs", description="查询所有用户的有效工单")
async def get_handoffs_endpoint(
        admin_service: AdminServiceDep,
        _: StaffRoleDep

):
    return await admin_service.get_handoffs()


@router.get("/handoffs/{handoff_id}/messages", description="查询工单对应的会话下的所有消息")
async def get_handoff_messages_endpoint(handoff_id: str,
                                        _: StaffRoleDep,
                                        admin_service: AdminServiceDep
                                        ):
    return await  admin_service.get_handoff_messages(handoff_id)


@router.post("/handoffs/{handoff_id}/accept", description="接收工单", status_code=status.HTTP_204_NO_CONTENT)
async def accept_handoff_endpoint(handoff_id: str,
                                  staff_role: StaffRoleDep,
                                  admin_service: AdminServiceDep
                                  ):
    return await  admin_service.accept_handoff(handoff_id, staff_role.user_id)


@router.post("/handoffs/{handoff_id}/messages", description="客服回复", status_code=status.HTTP_204_NO_CONTENT)
async def reply_messages_endpoint(handoff_id: str,
                                  _: StaffRoleDep,
                                  admin_service: AdminServiceDep,
                                  payload: ReplyMessageRequest
                                  ):
    return await  admin_service.reply_messages(handoff_id, payload)


@router.post("/handoffs/{handoff_id}/resolve", description="客服结束", status_code=status.HTTP_204_NO_CONTENT)
async def resolve_reply_endpoint(handoff_id: str,
                                 _: StaffRoleDep,
                                 admin_service: AdminServiceDep,
                                 ):
    return await  admin_service.resolve_reply(handoff_id)


@router.get("/admin/metrics", description="查询运营指标")
async def get_metrics_endpoint(
        _: AdminRoleDep,
        admin_service: AdminServiceDep,
) -> dict[str, Any]:
    return await admin_service.get_metrics()
