from contextlib import asynccontextmanager

from starlette.responses import JSONResponse

from app.core.logging import configure_logging, get_logger
from app.core.config import settings
from app.core.exceptions import ApplicationError

from fastapi import FastAPI, Request
import uvicorn
import sys

# 配置日志
configure_logging(settings.logging.level)
# 获取日志信息
logger = get_logger(__name__)


# 生命周期管理
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(f"【{settings.app.name}】应用启动中...")
    from app.infra.database import check_database, close_database
    from app.infra.checkpointer import init_checkpointer, close_checkpointer
    from app.agents.insurance_advisor import init_insurance_advisor_agent
    try:
        await check_database()
        checkpointer = await init_checkpointer()
        app.state.agent = await init_insurance_advisor_agent(checkpointer)
        yield
    finally:
        logger.info("应用关闭中... ")
        await close_database()
        await close_checkpointer()


# 初始化FastAPI
app = FastAPI(
    title=settings.app.name,
    debug=settings.app.debug,
    lifespan=lifespan
)

from app.modules.product.router import router as product_router
from app.modules.chat_threads.router import router as chat_threads_router
from app.modules.chat.router import router as chat_router


app.include_router(product_router)
app.include_router(chat_threads_router)
app.include_router(chat_router)


@app.get("/healthy")
async def read_healthy() -> dict[str, str]:
    logger.info("Healthy check")
    return {"message": "Healthy"}


@app.exception_handler(ApplicationError)
async def chat_thread_exception_handler(request: Request, exc: ApplicationError):
    logger.error(f"处理异常，请求路径：{request.url}，异常信息：{exc}")
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "code": exc.code,
            "message": exc.message
        }
    )


if __name__ == '__main__':
    uvicorn.run(
        "app.main:app",
        host=settings.app.host,
        port=settings.app.port,
        reload=False,
        loop="asyncio:SelectorEventLoop" if sys.platform == "win32" else "auto"
    )
