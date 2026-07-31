"""Formatters: PosixFormatter + JsonFormatter."""

import json
import logging
from datetime import datetime, timezone

# Стандартные атрибуты LogRecord — не включаем в JSON-мету
_LOG_RECORD_BUILTIN_ATTRS = frozenset({
    "name", "msg", "args", "created", "relativeCreated", "thread",
    "threadName", "process", "processName", "module", "funcName",
    "lineno", "filename", "pathname", "levelname", "levelno",
    "exc_info", "exc_text", "stack_info", "message", "taskName",
    "msecs",
})

_LEVEL_MAP = {
    "WARNING": "WARN",
    "CRITICAL": "ERROR",
}


def _extract_meta(record: logging.LogRecord, service: str) -> dict:
    """Извлечь extra-поля из LogRecord для JSON-меты."""
    meta = {}
    for key, val in record.__dict__.items():
        if key not in _LOG_RECORD_BUILTIN_ATTRS and key != "service" and not key.startswith("_"):
            meta[key] = val
    return meta


class PosixFormatter(logging.Formatter):
    """Формат: [ISO8601-UTC] [LEVEL] [service] message {json}

    POSIX-совместим: grep, jq, awk работают без проблем.
    """

    def __init__(self, service: str = "unknown"):
        super().__init__()
        self.service = service

    def format(self, record: logging.LogRecord) -> str:
        timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"
        level = _LEVEL_MAP.get(record.levelname, record.levelname)
        service = getattr(record, "service", self.service)
        message = record.getMessage()

        meta = _extract_meta(record, service)
        meta_str = (" " + json.dumps(meta, default=str)) if meta else ""

        if record.exc_info and record.exc_info[0]:
            exc_text = self.formatException(record.exc_info)
            return f"[{timestamp}] [{level}] [{service}] {message}{meta_str}\n{exc_text}"

        return f"[{timestamp}] [{level}] [{service}] {message}{meta_str}"


class JsonFormatter(logging.Formatter):
    """Структурированный JSON для Loki/ELK."""

    def __init__(self, service: str = "unknown"):
        super().__init__()
        self.service = service

    def format(self, record: logging.LogRecord) -> str:
        timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"
        level = _LEVEL_MAP.get(record.levelname, record.levelname)
        service = getattr(record, "service", self.service)
        message = record.getMessage()

        log_entry = {
            "timestamp": timestamp,
            "level": level,
            "service": service,
            "message": message,
        }

        meta = _extract_meta(record, service)
        if meta:
            log_entry.update(meta)

        if record.exc_info and record.exc_info[0]:
            log_entry["exception"] = self.formatException(record.exc_info)

        return json.dumps(log_entry, default=str)
