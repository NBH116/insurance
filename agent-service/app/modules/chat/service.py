from fastapi.sse import ServerSentEvent
from langchain_core.messages import HumanMessage
from langgraph.graph.state import CompiledStateGraph
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.chat.schemas import ChatRequest
from app.modules.chat_threads.exceptions import ChatThreadException
from app.modules.chat_threads.repository import ChatThreadRepository


class ChatService:

    def __init__(self, session: AsyncSession, agent: CompiledStateGraph):
        self.agent = agent
        self.repository = ChatThreadRepository(session)

    async def chat(self, user_id: int, request: ChatRequest) -> str:
        # 判断会话是否属于当前用户
        chat_thread = await self.repository.required_owner(user_id, request.thread_id)
        if not chat_thread:
            raise ChatThreadException

        # 组织消息和id调用agent进行chat
        message = {"message": [HumanMessage(content=request.message)]}  #
        config = {"configurable": {"thread_id": request.thread_id}}
        stream = await self.agent.astream_events(
            message,
            config,
            version="v3"
        )

        async for message in stream.messages:
            async for chunk in message.text:
                yield ServerSentEvent(data=chunk, event="message")

        yield ServerSentEvent(data="END", event="done")
