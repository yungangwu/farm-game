"""
FarmJoy - Structured JSON Logging Configuration
Configure via LOG_LEVEL env var (default: INFO)
"""

import json
import logging
import sys
from datetime import datetime, timezone
from pathlib import Path


class JSONFormatter(logging.Formatter):
    """Structured JSON log formatter for production."""

    def format(self, record: logging.LogRecord) -> str:
        log_entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
        }

        # Include exception info if present
        if record.exc_info and record.exc_info[0] is not None:
            log_entry["exception"] = self.formatException(record.exc_info)

        return json.dumps(log_entry, ensure_ascii=False)


def setup_logging(level: str = "INFO") -> None:
    """Configure application-wide structured logging."""
    log_level = getattr(logging, level.upper(), logging.INFO)

    # Root handler
    root_handler = logging.StreamHandler(sys.stdout)
    root_handler.setFormatter(JSONFormatter())

    # Application loggers
    app_logger = logging.getLogger("app")
    app_logger.setLevel(log_level)
    app_logger.handlers = [root_handler]
    app_logger.propagate = False

    # Uvicorn access logs (keep simpler format)
    uvicorn_access = logging.getLogger("uvicorn.access")
    uvicorn_access.setLevel(logging.WARNING)

    # Uvicorn error logs
    uvicorn_error = logging.getLogger("uvicorn.error")
    uvicorn_error.setLevel(log_level)
    uvicorn_error.handlers = [root_handler]
    uvicorn_error.propagate = False

    # SQLAlchemy - quiet in production
    sql_logger = logging.getLogger("sqlalchemy.engine")
    sql_logger.setLevel(logging.WARNING)

    # APScheduler
    scheduler_logger = logging.getLogger("apscheduler")
    scheduler_logger.setLevel(log_level)
    scheduler_logger.handlers = [root_handler]
    scheduler_logger.propagate = False

    # File logging (if /app/logs exists, e.g. in Docker)
    log_dir = Path("/app/logs")
    if log_dir.is_dir():
        file_handler = logging.FileHandler(log_dir / "app.log")
        file_handler.setFormatter(JSONFormatter())
        file_handler.setLevel(log_level)
        app_logger.addHandler(file_handler)
