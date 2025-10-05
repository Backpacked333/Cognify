import json
import logging
import logging.handlers
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional


class CustomFormatter(logging.Formatter):
    """Custom formatter with color support and structured output"""

    COLORS = {
        "DEBUG": "\033[36m",  # Cyan
        "INFO": "\033[32m",  # Green
        "WARNING": "\033[33m",  # Yellow
        "ERROR": "\033[31m",  # Red
        "CRITICAL": "\033[41m",  # Red background
    }
    RESET = "\033[0m"

    def format(self, record):
        if hasattr(record, "color") and record.color:
            record.levelname = (
                f"{self.COLORS.get(record.levelname, '')}"
                f"{record.levelname}"
                f"{self.RESET}"
            )
        return super().format(record)


def setup_logging(
    log_dir: Optional[Path] = None, level: int = logging.INFO, enable_json: bool = False
) -> None:
    """
    Configure logging with console and file handlers

    Args:
        log_dir: Directory for log files
        level: Logging level
        enable_json: Whether to enable JSON structured logging
    """
    logger = logging.getLogger()
    logger.setLevel(level)

    # Clear existing handlers
    logger.handlers.clear()

    # Console handler with color formatting
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)
    console_format = (
        "%(asctime)s - %(levelname)s - %(name)s - %(message)s"
        if not enable_json
        else lambda record: json.dumps(
            {
                "timestamp": datetime.fromtimestamp(record.created).isoformat(),
                "level": record.levelname,
                "logger": record.name,
                "message": record.getMessage(),
                "module": record.module,
                "function": record.funcName,
                "line": record.lineno,
            }
        )
    )
    console_handler.setFormatter(
        CustomFormatter(console_format)
        if not enable_json
        else logging.Formatter(console_format)
    )
    logger.addHandler(console_handler)

    # File handlers if log_dir is provided
    if log_dir:
        log_dir = Path(log_dir)
        log_dir.mkdir(parents=True, exist_ok=True)

        # Regular log file
        file_handler = logging.handlers.RotatingFileHandler(
            log_dir / "eeg_learning.log", maxBytes=10_000_000, backupCount=5  # 10MB
        )
        file_handler.setLevel(level)
        file_handler.setFormatter(
            logging.Formatter("%(asctime)s - %(levelname)s - %(name)s - %(message)s")
        )
        logger.addHandler(file_handler)

        # Error log file
        error_handler = logging.handlers.RotatingFileHandler(
            log_dir / "errors.log", maxBytes=10_000_000, backupCount=5
        )
        error_handler.setLevel(logging.ERROR)
        error_handler.setFormatter(
            logging.Formatter(
                "%(asctime)s - %(levelname)s - %(name)s - %(message)s\n"
                "Exception:\n%(exc_info)s\n"
            )
        )
        logger.addHandler(error_handler)


def get_logger(name: str) -> logging.Logger:
    """Get a logger with the specified name"""
    return logging.getLogger(name)
