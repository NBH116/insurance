from fastapi import APIRouter
from fastapi import Depends,Query
from decimal import Decimal
from sqlalchemy.ext.asyncio import AsyncSession

from app.common.schemas import PageResult
from app.infra.database import get_session

from app.modules.product.schemas import ProductResponse
from app.modules.product.service import ProductService

router = APIRouter(prefix="/api/v1/products", tags=["产品管理相关接口"])


async def get_product_service(session: AsyncSession = Depends(get_session)):
    return ProductService(session)

"""
分页查询产品列表
"""
@router.get("", response_model=PageResult[ProductResponse])
async def list_products_page(
        category: str | None = None,
        product_name: str | None = None,
        page: int = 1,
        page_size: int = 6,
        service: ProductService = Depends(get_product_service)
) -> PageResult[ProductResponse]:

    products, total = await service.list_products_page(category, product_name, page, page_size)

    return PageResult(
        items=products,
        total=total,
        page=page,
        page_size=page_size
    )

"""
查询产品候选列表
"""
@router.get("/candidates", response_model=list[ProductResponse])
async def list_product_candidates(
        service: ProductService = Depends(get_product_service),
        categories: list[str] = Query(min_length=1),
        premium_min: Decimal | None=None,
        limit_per_category: int | None = 5
) -> list[ProductResponse]:
    return await service.list_products_limit(categories=categories, premium_min=premium_min,
                                             limit_per_category=limit_per_category)
