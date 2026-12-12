import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.chat_threads.models import ChatThread


class ChatThreadRepository:

    def __init__(self, session: AsyncSession):
        self.session = session

    async def add(self, chat_thread: ChatThread):
        self.session.add(chat_thread)

    async def list_by_user_id(self, user_id: int):
        result = await self.session.execute(
            select(ChatThread)
            .where(ChatThread.user_id == user_id)
            .order_by(ChatThread.updated_at.desc(), ChatThread.created_at.desc())
        )
        return result.scalars().all()

    async def required_owner(self, user_id: int, id: str):
        result = await self.session.scalar(
            select(ChatThread)
            .where(ChatThread.user_id == user_id)
            .where(ChatThread.id == id)
        )
        return result

    async def delete(self, chat_thread: ChatThread):
        await self.session.delete(chat_thread)
