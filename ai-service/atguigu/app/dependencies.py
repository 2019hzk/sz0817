from typing import Annotated

from fastapi import Header, Depends, HTTPException, status, Request
from sqlalchemy.ext.asyncio import AsyncSession

from atguigu.agent.harness.run.executor import AgentExecutor
from atguigu.app.schemas import CurrentUser
from atguigu.app.service.admin import AdminService
from atguigu.app.service.auth import get_authorized_user
from atguigu.common.settings import get_settings
from atguigu.infrastructure.db import get_async_session

SessionDep = Annotated[AsyncSession, Depends(get_async_session)]


def required_user_role(authorization: Annotated[str | None, Header()] = None) -> CurrentUser:
    return get_authorized_user(authorization, "user")


def required_admin_role(authorization: Annotated[str | None, Header()] = None) -> CurrentUser:
    return get_authorized_user(authorization, "admin")


def require_internal_service(token: Annotated[str | None, Header(alias="X-Internal-Service-Token")] = None):
    """只允许 Customer Service 调用内部接口"""
    if token != get_settings().internal_service_token:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无效的内部访问令牌")


def get_executor(session: SessionDep, request: Request) -> AgentExecutor:
    return AgentExecutor(session, agent=request.app.state.agent)


def get_admin_service(session: SessionDep) -> AdminService:
    return AdminService(session=session)


AgentExecutorDep = Annotated[AgentExecutor, Depends(get_executor)]
AdminServiceDep = Annotated[AdminService, Depends(get_admin_service)]

UserInfoRole = Annotated[CurrentUser, Depends(required_user_role)]

AdminInfoRole = Annotated[CurrentUser, Depends(required_admin_role)]
