from typing import Generic
from typing import TypeVar

from pydantic import BaseModel, ConfigDict


class BaseSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)


# 定义泛型类型变量
T = TypeVar('T')


class PageResult(BaseSchema, Generic[T]):
    """
    分页结果
    items: 当前页数据
    total: 总数据条数
    page: 当前页码
    page_size: 每页数据条数
    """
    items: list[T]
    total: int
    page: int
    page_size: int
