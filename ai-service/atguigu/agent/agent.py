from langchain.agents import create_agent
from langchain.agents.middleware import ModelFallbackMiddleware

from atguigu.agent.harness.run.context import RequestContext
from atguigu.agent.harness.tool.catalog import TOOL_CATALOG
from atguigu.agent.llm.adapter import get_main_llm_model_client, get_fallback_llm_model_client
from atguigu.agent.llm.prompt import BASE_PROMPT


def create_ai_agent():
    """
    agent 入口函数
    :return:
    """

    return create_agent(  # type: ignore
        model=get_main_llm_model_client(),
        tools=TOOL_CATALOG.get_agent_tools(),
        system_prompt=BASE_PROMPT,
        name="智能客服智能体",
        middleware=[
            ModelFallbackMiddleware(get_fallback_llm_model_client())
        ],
        context_schema=RequestContext

    )
