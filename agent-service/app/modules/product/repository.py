from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession
from app.modules.product.models import Product
from sqlalchemy import select, func


class ProductRepository:

    def __init__(self, session: AsyncSession):
        self.session = session

    # 统计符合查询条件的产品数量
    async def count_product(
            self,
            category: str | None = None,
            product_name: str | None = None
    ) -> int:
        conditions = [Product.status == "active"]
        if category:
            conditions.append(Product.category == category)
        if product_name:
            conditions.append(Product.name.ilike(f"%{product_name}%"))

        total = await self.session.scalar(
            select(func.count()).select_from(Product).where(*conditions)
        )
        return int(total or 0)

    # 根据查询条件分页查询产品
    async def query_product_page(
            self,
            category: str | None = None,
            product_name: str | None = None,
            offset: int | None = None,
            page_size: int | None = None
    ) -> list[Product]:
        # 构建查询条件（动态条件）
        conditions = [Product.status == "active"]
        if category:
            conditions.append(Product.category == category)
        if product_name:
            conditions.append(Product.name.ilike(f"%{product_name}%"))

        result = await self.session.execute(
            select(Product)
            .where(*conditions)
            .order_by(Product.id.asc())
            .offset(offset)
            .limit(page_size)
        )
        return result.scalars().all()

    # 根据类别和最低保费查询产品，并限制每类产品的数量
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
