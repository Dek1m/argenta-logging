"""setup_logging: единая точка инициализации логирования."""

import logging
import os
import sys

from .formatter import PosixFormatter, JsonFormatter
from .filter import RequestContextFilter

SERVICE_NAME = os.environ.get("SERVICE_NAME", "unknown").lower()


def setup_logging(
    service: str | None = None,
    level: str | None = None,
    fmt: str = "posix",
    stream=None,
) -> None:
    """Настроить глобальный логгер.

    Args:
        service: Имя сервиса в логах. По умолчанию из env SERVICE_NAME.
        level: Уровень логирования (DEBUG/INFO/WARN/ERROR). По умолчанию из env LOG_LEVEL.
        fmt: Формат - "posix" (человекочитаемый) или "json" (для прода).
        stream: Куда писать. По умолчанию stdout.
    """
    svc = service or SERVICE_NAME
    level_name = (level or os.environ.get("LOG_LEVEL", "INFO")).upper()
    log_level = getattr(logging, level_name, logging.INFO)

    if fmt == "json":
        formatter = JsonFormatter(service=svc)
    else:
        formatter = PosixFormatter(service=svc)

    handler = logging.StreamHandler(stream or sys.stdout)
    handler.setFormatter(formatter)
    handler.addFilter(RequestContextFilter())

    root = logging.getLogger()
    root.setLevel(log_level)
    root.handlers.clear()
    root.addHandler(handler)
