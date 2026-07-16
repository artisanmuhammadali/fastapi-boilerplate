import logging
from pathlib import Path
from logging.handlers import TimedRotatingFileHandler

# Create logs directory
log_dir = Path("logs")
log_dir.mkdir(exist_ok=True)

logger = logging.getLogger("app")
logger.setLevel(logging.ERROR)

# Prevent duplicate handlers if this module is imported multiple times
if not logger.handlers:
    handler = TimedRotatingFileHandler(
        filename=log_dir / "app.log",
        when="midnight",      # Rotate every midnight
        interval=1,
        backupCount=30,       # Keep last 30 log files
        encoding="utf-8",
    )

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    )

    handler.setFormatter(formatter)
    handler.setLevel(logging.ERROR)

    logger.addHandler(handler)

# Don't send logs to the root logger (avoids Uvicorn logs)
logger.propagate = False