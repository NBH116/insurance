from langchain_core.messages import HumanMessage, AIMessage
from langgraph.graph.state import CompiledStateGraph
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.chat_threads.exceptions import ChatThreadException
from app.modules.chat_threads.models import ChatThread
from app.modules.chat_threads.repository import ChatThreadRepository
from app.modules.chat_threads.schemas import ChatMessageResponse, ChatHistoryResponse


class ChatThreadService:

    def __init__(self, session: AsyncSession, agent: CompiledStateGraph):
        self.session = session
        self.repository = ChatThreadRepository(session)
        self.agent = agent

    async def add(self, user_id: int, title: str):
        async with self.session.begin():
            chat_thread = ChatThread(user_id=user_id, title=title)
            await self.repository.add(chat_thread)
            return chat_thread

    async def list_by_user_id(self, user_id: int):
        return await self.repository.list_by_user_id(user_id)

    async def update_title(self, id: str, user_id: int, required_title: str):
        async with self.session.begin():
            chat_thread = await self.repository.required_owner(user_id, id)
            if not chat_thread:
                raise ChatThreadException()
            chat_thread.title = required_title

            await self.session.flush()
            await self.session.refresh(chat_thread)

            return chat_thread

    async def delete(self, user_id: int, thread_id: str):
        async with self.session.begin():
            chat_thread = await self.repository.required_owner(user_id, thread_id)
            if not chat_thread:
                raise ChatThreadException()
            # 删除会话历史信息
            await self.agent.checkpointer.adelete_thread(thread_id)
            # 删除会话
            await self.repository.delete(chat_thread)

    # 获取会话历史
    async def get_chat_history(self, thread_id: str, user_id: int):
        # 查询会话是否属于当前用户
        chat_thread = await self.repository.required_owner(user_id, thread_id)
        if not chat_thread:
            raise ChatThreadException()
        # 拿到会话快照
        config = {"configurable": {"thread_id": thread_id}}
        state_snapshot = await self.agent.aget_state(config)

        messages = []

        for message in state_snapshot.values.get("messages", []):
            if isinstance(message, HumanMessage):
                role = "user"
            elif isinstance(message, AIMessage):
                role = "assistant"
            else:
                continue
            if message.text:
                messages.append(ChatMessageResponse(role=role, content=message.text))

        return ChatHistoryResponse(thread_id=thread_id, messages=messages)
