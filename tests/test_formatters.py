"""Тесты для argenta_logging — запуск: python3 -m tests.test_formatters"""

import json
import logging
import re
import sys
import os

# Добавляем корень проекта в путь
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from argenta_logging.formatter import PosixFormatter, JsonFormatter
from argenta_logging.filter import RequestContextFilter, request_id_var
from argenta_logging.utils import measure_duration, get_logger
from argenta_logging.setup import setup_logging


def _make_record(level=logging.INFO, msg="test message", exc_info=None):
    record = logging.LogRecord("test", level, "", 0, msg, (), exc_info)
    return record


# ─── PosixFormatter ──────────────────────────────────────────────


def test_posix_basic_format():
    fmt = PosixFormatter(service="test")
    result = fmt.format(_make_record())
    assert "[INFO]" in result
    assert "[test]" in result
    assert "test message" in result


def test_posix_timestamp_format():
    fmt = PosixFormatter(service="test")
    result = fmt.format(_make_record())
    ts_match = re.search(r"\[(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{3}Z)\]", result)
    assert ts_match is not None, f"No ISO timestamp found in: {result}"


def test_posix_level_mapping():
    fmt = PosixFormatter(service="test")
    for py_level, expected in [
        (logging.WARNING, "WARN"),
        (logging.CRITICAL, "ERROR"),
        (logging.INFO, "INFO"),
        (logging.DEBUG, "DEBUG"),
        (logging.ERROR, "ERROR"),
    ]:
        result = fmt.format(_make_record(level=py_level))
        assert f"[{expected}]" in result, f"Expected [{expected}] in: {result}"


def test_posix_json_meta():
    fmt = PosixFormatter(service="test")
    record = _make_record()
    record.session_id = "ses_123"
    record.duration_ms = 42.3
    result = fmt.format(record)

    json_part = result.split("test message ")[-1]
    data = json.loads(json_part)
    assert data["session_id"] == "ses_123"
    assert data["duration_ms"] == 42.3


def test_posix_no_meta_when_empty():
    fmt = PosixFormatter(service="test")
    result = fmt.format(_make_record())
    assert result.endswith("test message")


def test_posix_exception():
    fmt = PosixFormatter(service="test")
    try:
        raise ValueError("boom")
    except ValueError:
        exc_info = sys.exc_info()

    record = _make_record(level=logging.ERROR, msg="error occurred", exc_info=exc_info)
    result = fmt.format(record)
    assert "[ERROR]" in result
    assert "error occurred" in result
    assert "ValueError: boom" in result


def test_posix_custom_service_from_record():
    fmt = PosixFormatter(service="default")
    record = _make_record()
    record.service = "custom-svc"
    result = fmt.format(record)
    assert "[custom-svc]" in result


# ─── JsonFormatter ───────────────────────────────────────────────


def test_json_valid_output():
    fmt = JsonFormatter(service="test")
    result = fmt.format(_make_record())
    data = json.loads(result)
    assert data["level"] == "INFO"
    assert data["service"] == "test"
    assert data["message"] == "test message"


def test_json_timestamp_format():
    fmt = JsonFormatter(service="test")
    result = fmt.format(_make_record())
    data = json.loads(result)
    assert re.match(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{3}Z", data["timestamp"])


def test_json_level_mapping():
    fmt = JsonFormatter(service="test")
    for py_level, expected in [(logging.WARNING, "WARN"), (logging.CRITICAL, "ERROR")]:
        result = fmt.format(_make_record(level=py_level))
        data = json.loads(result)
        assert data["level"] == expected


def test_json_extra_fields():
    fmt = JsonFormatter(service="test")
    record = _make_record()
    record.request_id = "req_abc"
    result = fmt.format(record)
    data = json.loads(result)
    assert data["request_id"] == "req_abc"


def test_json_exception():
    fmt = JsonFormatter(service="test")
    try:
        raise RuntimeError("fail")
    except RuntimeError:
        exc_info = sys.exc_info()

    record = _make_record(level=logging.ERROR, msg="err", exc_info=exc_info)
    result = fmt.format(record)
    data = json.loads(result)
    assert "exception" in data
    assert "RuntimeError: fail" in data["exception"]


# ─── RequestContextFilter ────────────────────────────────────────


def test_filter_adds_request_id():
    filt = RequestContextFilter()
    record = _make_record()
    request_id_var.set("req_123")
    filt.filter(record)
    assert record.request_id == "req_123"


def test_filter_default_empty():
    filt = RequestContextFilter()
    record = _make_record()
    request_id_var.set("")
    filt.filter(record)
    assert not hasattr(record, "request_id")


# ─── MeasureDuration ─────────────────────────────────────────────


def test_measure_duration_sync_success():
    logger = logging.getLogger("test.duration")
    logger.setLevel(logging.DEBUG)
    with measure_duration(logger, "test-op"):
        pass


def test_measure_duration_sync_exception():
    logger = logging.getLogger("test.duration")
    raised = False
    try:
        with measure_duration(logger, "test-op"):
            raise ValueError("boom")
    except ValueError:
        raised = True
    assert raised


# ─── get_logger ──────────────────────────────────────────────────


def test_get_logger():
    logger = get_logger("my.module")
    assert isinstance(logger, logging.Logger)
    assert logger.name == "my.module"


# ─── setup_logging ───────────────────────────────────────────────


def test_setup_posix(capsys=None):
    setup_logging(service="test-svc", level="DEBUG", fmt="posix")
    logger = logging.getLogger("test.setup.posix")
    logger.info("hello posix")

    # Проверяем через handler
    root = logging.getLogger()
    assert len(root.handlers) > 0


def test_setup_json():
    setup_logging(service="test-svc", level="DEBUG", fmt="json")
    logger = logging.getLogger("test.setup.json")
    logger.info("hello json")

    root = logging.getLogger()
    assert len(root.handlers) > 0


def test_setup_level_filtering():
    setup_logging(service="test", level="WARN", fmt="posix")
    logger = logging.getLogger("test.level.filter")
    logger.info("should not appear")
    # Не должно упасть


# ─── Запуск ──────────────────────────────────────────────────────


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    passed = 0
    failed = 0
    errors = []

    for test in tests:
        try:
            test()
            passed += 1
            print(f"  ✓ {test.__name__}")
        except Exception as e:
            failed += 1
            errors.append((test.__name__, e))
            print(f"  ✗ {test.__name__}: {e}")

    print(f"\n{'='*50}")
    print(f"Results: {passed} passed, {failed} failed")
    if errors:
        print("\nFailures:")
        for name, err in errors:
            print(f"  {name}: {err}")
        sys.exit(1)
    else:
        print("All tests passed!")
