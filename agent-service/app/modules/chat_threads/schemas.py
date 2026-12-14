from uuid import UUID
from datetime import datetime

from pydantic import Field, field_validator
from typing import Literal

from app.common.schemas import BaseSchema


# 客服会话创建
class ChatThreadCreate(BaseSchema):
    title: str = Field(default="新会话", min_length=1, max_length=200)

    @field_validator("title", mode="before")
    @classmethod
    def normalize_title(cls, value: str) -> str:
        return value.strip()


# 客服会话响应
class ChatThreadResponse(BaseSchema):
    id: UUID
    title: str
    created_at: datetime
    updated_at: datetime


# 历史消息
class ChatMessageResponse(BaseSchema):
    role: Literal["user", "assistant"]
    content: str


# 会话历史响应
class ChatHistoryResponse(BaseSchema):
    thread_id: UUID
    messages: list[ChatMessageResponse]
