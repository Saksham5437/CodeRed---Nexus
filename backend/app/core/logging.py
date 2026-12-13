import logging
import sys
from typing import Any


def configure_logging(level: str = "INFO") -> None:
    """Configure structured root and uvicorn application logging."""
    numeric_level = getattr(logging, level.upper(), logging.INFO)
    log_format = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"

    logging.basicConfig(
        level=numeric_level,
        format=log_format,
        handlers=[logging.StreamHandler(sys.stdout)],
        force=True,
    )


def get_logger(name: str, extra: dict[str, Any] | None = None) -> logging.Logger:
    """Return a module logger."""
    logger = logging.getLogger(name)
    if extra:
        return logging.LoggerAdapter(logger, extra)  # type: ignore[return-value]
    return logger
