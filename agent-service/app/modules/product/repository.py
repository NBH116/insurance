from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession
from app.modules.product.models import Product
from sqlalchemy import select


class ProductRepository:

    def __init__(self, session: AsyncSession):
        self.session = session

    async def query_by_category(self, category: str | None = None):
        # 构建查询条件（动态条件）
        conditions = [Product.status == "active"]
        if category:
            conditions.append(Product.category == category)

        result = await self.session.execute(
            select(Product)
            .where(*conditions)
            .order_by(Product.id.asc())
        )
        return result.scalars().all()

    async def query_by_category_limit(
            self,
            category: str,
            premium_min: Decimal | None,
            limit_per_category: int | None = 5
    ):
        conditions = [Product.status == "active", Product.category == category]
        if premium_min:
            conditions.append(Product.min_premium < premium_min)

        result = await self.session.execute(
            select(Product)
            .where(*conditions)
            .order_by(Product.id.asc())
            .limit(limit_per_category)
        )
        return result.scalars().all()
