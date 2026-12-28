"""Structured logging helpers. Never log row payloads or PII."""

import json
import logging
from typing import Any


def log_event(logger: logging.Logger, **fields: Any) -> None:
    logger.info(json.dumps(fields, default=str, sort_keys=True))
