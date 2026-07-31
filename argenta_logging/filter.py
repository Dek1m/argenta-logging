"""RequestContextFilter: correlation ID через contextvars."""

import contextvars
import logging

request_id_var: contextvars.ContextVar[str] = contextvars.ContextVar("request_id", default="")


class RequestContextFilter(logging.Filter):
    """Добавляет request_id из contextvars во все записи лога."""

    def filter(self, record: logging.LogRecord) -> bool:
        record.request_id = request_id_var.get("")
        return True
