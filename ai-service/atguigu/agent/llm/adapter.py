"""

模型客户端适配模块

"""

from langchain_deepseek import ChatDeepSeek
from langchain_openai import ChatOpenAI
from atguigu.common.settings import get_settings
from typesafe_sdk import  AsyncTypeSafeClient


def get_main_llm_model_client():
    settings = get_settings()

    return ChatDeepSeek(
        model=settings.llm_model,
        api_key=settings.llm_api_key,
        base_url=settings.llm_base_url,
        timeout=settings.llm_timeout_seconds,
        max_retries=settings.llm_max_retries,
        extra_body={"thinking": {"type": "disabled"}}
    )


def get_fallback_llm_model_client():
    settings = get_settings()

    return ChatOpenAI(
        model=settings.llm_fallback_model,
        api_key=settings.llm_fallback_api_key,
        base_url=settings.llm_fallback_base_url,
        timeout=settings.llm_timeout_seconds,
        max_retries=settings.llm_fallback_max_retries
    )


def get_jev_client() -> AsyncTypeSafeClient:
    """获取 TypeSafe Jev 模型客户端实例"""
    settings = get_settings()
    return AsyncTypeSafeClient(
        api_key=settings.typesafe_api_key,
        base_url=settings.typesafe_base_url,
        model=settings.typesafe_model
    )
