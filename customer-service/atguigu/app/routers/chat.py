from fastapi import APIRouter

from atguigu.app.depencies import ChatServiceDep, UserRoleDep

router = APIRouter(prefix="/api/v1", tags=["对话聊天、加载历史对话路由"])

"""
机制：依赖注入 Depends, Annotated[类型,元数据【值】]
路由层：1. 接客户端发送的数据，2. 调用逻辑处理，3.将处理后的结果返回给客户端
"""


@router.post("/chat/messages")
async def chat_endpoint(
        chat_service: ChatServiceDep,
        user_role_info: UserRoleDep
):
    # 1. 接收客户端的数据
    # 2. 调用service组件进行逻辑处理
    processed_result = chat_service.process_chat()

    # 3. 返回给客户端需要的数据    
    return processed_result
