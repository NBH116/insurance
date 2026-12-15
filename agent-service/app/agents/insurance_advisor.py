from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from app.core.config import settings
from app.infra.checkpointer import AsyncPostgresSaver
from app.agents.tools import query_candidate_products

SYSTEM_PROMPT = """
你是“安心保”的智能保险顾问。
你需要使用专业、准确、容易理解的语言回答用户的保险问题。
当信息不足时，应先向用户追问，不要编造保险产品或保障内容。
"""

async def init_insurance_advisor_agent(checkpointer: AsyncPostgresSaver):
    """初始化保险顾问agent"""

    model = init_chat_model(
        model=settings.llm.dashscope_model,
        api_key=settings.llm.dashscope_api_key,
        model_provider="openai",
        base_url=settings.llm.dashscope_base_url,
        extra_body={"enable_thinking": False}
    )

    """定义工具"""
    tools = [query_candidate_products]

    """创建代理"""
    agent = create_agent(
        model=model,
        tools=tools,
        checkpointer=checkpointer,
        system_prompt=SYSTEM_PROMPT,
    )
    """返回代理"""
    return agent
