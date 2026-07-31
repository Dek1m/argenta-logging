"""RequestContextFilter: correlation ID через contextvars."""

import contextvars
import logging

request_id_var: contextvars.ContextVar[str] = contextvars.ContextVar("request_id", default="")


class RequestContextFilter(logging.Filter):
    """Добавляет request_id из contextvars во все записи лога."""

    def filter(self, record: logging.LogRecord) -> bool:
        rid = request_id_var.get("")
        if rid:
            record.request_id = rid
        return True
