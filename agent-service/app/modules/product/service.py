from decimal import Decimal
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.product.models import Product
from app.modules.product.repository import ProductRepository


class ProductService:

    def __init__(self, session: AsyncSession):
        self.session = session
        self.repository = ProductRepository(session)

    async def list_products_page(
            self,
            category: str | None = None,
            product_name: str | None = None,
            page: int | None = None,
            page_size: int | None = None
    ):
        offset = (page - 1) * page_size if page and page_size else None

        total = await self.repository.count_product(category, product_name)
        products = await self.repository.query_product_page(category, product_name, offset, page_size)

        return products, total

    async def list_products_limit(
            self,
            categories: list[str],
            premium_min: Decimal | None,
            limit_per_category: int | None = 5):
        products: list[Product] = []

        for category in dict.fromkeys(categories):
            products.extend(await self.repository.query_by_category_limit(category, premium_min, limit_per_category))

        return products
