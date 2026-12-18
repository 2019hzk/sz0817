from typing import Any

from fastapi import APIRouter, status

from atguigu.app.dependencies import ChatServiceDep, UserRoleDep
from atguigu.app.schemas import ChatMessageRequest

router = APIRouter(prefix="/api/v1", tags=["对话聊天、加载历史对话路由"])

"""
机制：依赖注入 Depends, Annotated[类型,元数据【值】]
路由层：1. 接客户端发送的数据，2. 调用逻辑处理，3.将处理后的结果返回给客户端
"""


@router.post("/chat/messages", status_code=status.HTTP_204_NO_CONTENT)
async def chat_endpoint(
        chat_service: ChatServiceDep,
        user_role_info: UserRoleDep,
        payload: ChatMessageRequest
):
    await chat_service.process_chat(user_role_info.user_id, payload)


@router.get("/chat/history")
async def get_chat_history_endpoint(user_role_info: UserRoleDep,
                                    chat_service: ChatServiceDep) -> dict[str, Any]:
    return await chat_service.get_chat_history(user_role_info.user_id)
