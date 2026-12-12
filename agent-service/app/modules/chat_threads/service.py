from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.chat_threads.exceptions import ChatThreadException
from app.modules.chat_threads.models import ChatThread
from app.modules.chat_threads.repository import ChatThreadRepository


class ChatThreadService:

    def __init__(self, session: AsyncSession):
        self.session = session
        self.repository = ChatThreadRepository(session)

    async def add(self, user_id: int, title: str):
        async with self.session.begin():
            chat_thread = ChatThread(user_id=user_id, title=title)
            await self.repository.add(chat_thread)
            return chat_thread

    async def list_by_user_id(self, user_id: int):
        return await self.repository.list_by_user_id(user_id)

    async def update_title(self,id: str, user_id: int,  required_title: str):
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
            await self.repository.delete(chat_thread)
