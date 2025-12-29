"""Modular logging configuration for Kids Daily Helper application."""

import logging
import sys
from pathlib import Path
from logging.handlers import RotatingFileHandler

from kids_daily_helper.config import settings


def setup_logger(name: str = "kids_daily_helper") -> logging.Logger:
    """
    Set up and configure logger with console and file handlers.

    Args:
        name: Logger name

    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, settings.log_level.upper()))

    # Avoid adding handlers multiple times
    if logger.handlers:
        return logger

    # Create formatters
    detailed_formatter = logging.Formatter(
        fmt="%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    simple_formatter = logging.Formatter(
        fmt="%(asctime)s - %(levelname)s - %(message)s", datefmt="%Y-%m-%d %H:%M:%S"
    )

    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(simple_formatter)
    logger.addHandler(console_handler)

    # File handler with rotation
    log_file = Path(settings.log_file)
    log_file.parent.mkdir(parents=True, exist_ok=True)

    # Parse rotation size (e.g., "10 MB" -> 10 * 1024 * 1024)
    rotation_parts = settings.log_rotation.split()
    max_bytes = int(rotation_parts[0]) * 1024 * 1024  # Convert MB to bytes

    file_handler = RotatingFileHandler(
        filename=log_file, maxBytes=max_bytes, backupCount=5, encoding="utf-8"
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(detailed_formatter)
    logger.addHandler(file_handler)

    return logger


# Global logger instance
logger = setup_logger()
