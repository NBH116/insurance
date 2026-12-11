from app.core.exceptions import ApplicationError


class ChatThreadException(ApplicationError):
    status_code = 400
    code = "CHAT_THREAD_NOT_FOUND"
    message = "当前会话不存在或者不属于当前用户"
