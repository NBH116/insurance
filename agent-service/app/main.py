from contextlib import asynccontextmanager

from app.core.logging import configure_logging, get_logger
from app.core.config import settings
from fastapi import FastAPI
import uvicorn

# 配置日志
configure_logging(settings.logging.level)
# 获取日志信息
logger = get_logger(__name__)


# 生命周期管理
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(f"【{settings.app.name}】应用启动中...")
    from app.infra.database import check_database, close_database
    try:
        await check_database()
        yield
    finally:
        logger.info("应用关闭中... ")
        await close_database()


# 初始化FastAPI
app = FastAPI(
    title=settings.app.name,
    debug=settings.app.debug,
    lifespan=lifespan
)

from app.modules.product.router import router as product_router
from app.modules.chat_threads.router import router as chat_threads_router


app.include_router(product_router)
app.include_router(chat_threads_router)


@app.get("/healthy")
async def read_healthy() -> dict[str, str]:
    logger.info("Healthy check")
    return {"message": "Healthy"}


if __name__ == '__main__':
    uvicorn.run(
        "app.main:app",
        host=settings.app.host,
        port=settings.app.port,
        reload=False
    )
