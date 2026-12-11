from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession
from app.modules.product.repository import ProductRepository


class ProductService:

    def __init__(self, session: AsyncSession):
        self.session = session
        self.repository = ProductRepository(session)

    async def list_products(self, category: str | None = None):
        return await self.repository.query_by_category(category)

    async def list_products_limit(
            self, categories: list[str],
            premium_min: Decimal | None,
            limit_per_category: int | None = 5):
        products: list[Product] = []
        for category in categories:
            products.extend(await self.repository.query_by_category_limit(category, premium_min, limit_per_category))
        return products
