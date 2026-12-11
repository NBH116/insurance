from fastapi import APIRouter
from fastapi import Depends,Query
from decimal import Decimal
from sqlalchemy.ext.asyncio import AsyncSession

from app.infra.database import get_session

from app.modules.product.schemas import ProductResponse
from app.modules.product.service import ProductService

router = APIRouter(prefix="/api/v1/products", tags=["产品管理相关接口"])


async def get_product_service(session: AsyncSession = Depends(get_session)):
    return ProductService(session)


@router.get("", response_model=list[ProductResponse])
async def list_products(
        category: str | None = None,
        service: ProductService = Depends(get_product_service)
) -> list[ProductResponse]:
    return await service.list_products(category=category)


@router.get("/candidates", response_model=list[ProductResponse])
async def list_product_candidates(
        service: ProductService = Depends(get_product_service),
        categories: list[str] = Query(min_length=1),
        premium_min: Decimal | None=None,
        limit_per_category: int | None = 5
) -> list[ProductResponse]:
    return await service.list_products_limit(categories=categories, premium_min=premium_min,
                                             limit_per_category=limit_per_category)
