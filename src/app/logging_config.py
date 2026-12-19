"""Конфігурація структурованого JSON-логування для застосунку."""

import json
import logging
import sys
from datetime import datetime, timezone
from typing import Any


class JsonFormatter(logging.Formatter):
    """Форматує записи логування у JSON-рядок у UTF-8."""

    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "ts": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname.lower(),
            "event": record.getMessage(),
        }

        extra_fields = getattr(record, "fields", {})
        if isinstance(extra_fields, dict):
            payload.update(extra_fields)

        return json.dumps(payload, ensure_ascii=False)


def configure_logging() -> logging.Logger:
    """Налаштовує та повертає логер 'app' без дублювання при reload."""
    logger = logging.getLogger("app")
    logger.setLevel(logging.INFO)
    logger.propagate = False

    has_stdout_json_handler = any(
        isinstance(handler, logging.StreamHandler)
        and getattr(handler, "stream", None) is sys.stdout
        and isinstance(handler.formatter, JsonFormatter)
        for handler in logger.handlers
    )

    if not has_stdout_json_handler:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(JsonFormatter())
        logger.addHandler(handler)

    return logger
