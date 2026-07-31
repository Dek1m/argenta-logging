# argenta-logging

Unified logging library for Argenta Team Python services.

## Quick Start

```python
from argenta_logging import setup_logging, get_logger, measure_duration

# Init once at startup
setup_logging(service="selti", level="INFO", fmt="posix")

logger = get_logger(__name__)
logger.info("Session processed", extra={"session_id": "ses_123"})

# Measure operation duration
with measure_duration(logger, "embed"):
    embedding.embed(text)
```

## API

### `setup_logging(service, level, fmt, stream)`

| Param | Default | Description |
|-------|---------|-------------|
| `service` | `SERVICE_NAME` env | Service name in logs |
| `level` | `LOG_LEVEL` env or `INFO` | DEBUG / INFO / WARN / ERROR |
| `fmt` | `"posix"` | `"posix"` or `"json"` |
| `stream` | `sys.stdout` | Output stream |

### `get_logger(name)`

Returns `logging.getLogger(name)`.

### `measure_duration(logger, message, level, **extra)`

Context manager that logs operation duration in ms.

### `request_id_var`

`contextvars.ContextVar[str]` — set correlation ID for request tracing.

## Formatters

- **PosixFormatter**: `[2026-07-30T18:00:00.000Z] [INFO] [selti] msg {"key": "val"}`
- **JsonFormatter**: `{"timestamp":"...","level":"INFO","service":"selti","message":"msg"}`

## Level Mapping

Python `WARNING` → `WARN`, `CRITICAL` → `ERROR` (Argenta standard).

## Install

```bash
pip install -e ".[dev]"
```
