"""Утилиты: MeasureDuration, get_logger."""

import logging
import time
from contextlib import contextmanager
from typing import Any


def get_logger(name: str) -> logging.Logger:
    """Получить именованный логгер.

    Использование: logger = get_logger(__name__)
    """
    return logging.getLogger(name)


@contextmanager
def measure_duration(logger: logging.Logger, message: str = "Operation completed", level: int = logging.INFO, **extra: Any):
    """Контекстный менеджер для замера времени выполнения.

    Использование:
        with measure_duration(logger, "embed"):
            embedding.embed(text)
        # → [2026-07-30T18:00:00.000Z] [INFO] [selti] embed (42.3ms) {"duration_ms": 42.3}
    """
    start = time.monotonic()
    try:
        yield
    finally:
        duration_ms = round((time.monotonic() - start) * 1000, 1)
        logger.log(level, "%s (%.1fms)", message, duration_ms, extra={"duration_ms": duration_ms, **extra})
