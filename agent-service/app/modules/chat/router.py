from fastapi import APIRouter, Depends, Request, Header
from fastapi.sse import EventSourceResponse
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Annotated

from app.infra.database import get_session

from app.modules.chat.schemas import ChatRequest
from app.modules.chat.service import ChatService

router = APIRouter(prefix="/api/v1/chat", tags=["与AI对话接口"])


async def get_chat_service(request: Request, session: AsyncSession = Depends(get_session)):
    agent = request.app.state.agent
    return ChatService(session, agent)


@router.post("",response_class=EventSourceResponse)
async def chat(
        request: ChatRequest,
        user_id: Annotated[str | None, Header(alias="X-User-Id")],
        service: ChatService = Depends(get_chat_service)
):
    async for event in service.chat(int(user_id), request):
        yield event
