from typing import Annotated

from fastapi import APIRouter, Depends, Header, status, Response, Request

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.chat_threads.schemas import ChatThreadResponse, ChatThreadCreate, ChatHistoryResponse
from app.modules.chat_threads.service import ChatThreadService
from app.infra.database import get_session

router = APIRouter(prefix="/api/v1/chat-threads", tags=["会话管理接口"])


def get_chatThread_service(
        request: Request,
        session: AsyncSession = Depends(get_session)
):
    agent = request.app.state.agent
    return ChatThreadService(session, agent)


@router.post("", response_model=ChatThreadResponse)
async def create_chat_thread(
        request: ChatThreadCreate,
        user_id: Annotated[str | None, Header(alias="X-User-Id")],
        service: ChatThreadService = Depends(get_chatThread_service)
):
    return await service.add(int(user_id), request.title)


@router.get("", response_model=list[ChatThreadResponse])
async def get_chat_threads(
        user_id: Annotated[str | None, Header(alias="X-User-Id")],
        service: ChatThreadService = Depends(get_chatThread_service)
):
    return await service.list_by_user_id(int(user_id))


@router.patch("/{thread_id}", response_model=ChatThreadResponse)
async def update_chat_thread(
        thread_id: str,
        request: ChatThreadCreate,
        user_id: Annotated[str | None, Header(alias="X-User-Id")],
        service: ChatThreadService = Depends(get_chatThread_service)
):
    return await service.update_title(thread_id, int(user_id), request.title)


@router.delete("/{thread_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_chat_thread(
        thread_id: str,
        user_id: Annotated[str | None, Header(alias="X-User-Id")],
        service: ChatThreadService = Depends(get_chatThread_service)
) -> Response:
    await service.delete(int(user_id), thread_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# 获取当前会话历史消息
@router.get("/{thread_id}/messages", response_model=ChatHistoryResponse)
async def get_chat_history_messages(
        thread_id: str,
        user_id: Annotated[str | None, Header(alias="X-User-Id")],
        service: ChatThreadService = Depends(get_chatThread_service)
):
    return await service.get_chat_history(thread_id, int(user_id))
