from langchain.agents import create_agent
from langchain.agents.middleware import ModelFallbackMiddleware

from atguigu.agent.harness.run.context import RequestContext
from atguigu.agent.llm.adapter import get_main_llm_model_client, get_fallback_llm_model_client


def create_ai_agent():
    """
    agent 入口函数
    :return:
    """

    return create_agent(  # type: ignore
        model=get_main_llm_model_client(),
        tools=[],
        name="智能客服智能体",
        middleware=[
            ModelFallbackMiddleware(get_fallback_llm_model_client())
        ],
        context_schema=RequestContext

    )
