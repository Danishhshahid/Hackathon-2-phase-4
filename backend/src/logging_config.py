"""Logging configuration for the MCP Server and Task Tools."""
import logging
import sys
from typing import Dict, Any
from logging.handlers import RotatingFileHandler
import os

from .config import config


def setup_logging() -> None:
    """Configure application-wide logging settings.

    Sets up logging with appropriate formatters and handlers based on the environment.
    """
    # Clear any existing handlers
    for handler in logging.root.handlers[:]:
        logging.root.removeHandler(handler)

    # Configure the root logger
    logging.basicConfig(
        level=logging.DEBUG if config.DEBUG else logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        handlers=[
            logging.StreamHandler(sys.stdout),
        ]
    )

    # If in production, add file handler with rotation
    if config.ENVIRONMENT == "production":
        log_dir = "logs"
        os.makedirs(log_dir, exist_ok=True)

        file_handler = RotatingFileHandler(
            os.path.join(log_dir, "app.log"),
            maxBytes=10*1024*1024,  # 10MB
            backupCount=5
        )
        file_handler.setLevel(logging.INFO)
        file_formatter = logging.Formatter(
            "%(asctime)s [%(levelname)s] %(name)s [%(filename)s:%(lineno)d]: %(message)s"
        )
        file_handler.setFormatter(file_formatter)

        logging.getLogger().addHandler(file_handler)

    # Configure specific loggers
    configure_loggers()


def configure_loggers() -> None:
    """Configure specific loggers with appropriate levels."""
    # SQLAlchemy logging
    logging.getLogger("sqlalchemy.engine").setLevel(
        logging.INFO if config.DEBUG else logging.WARNING
    )

    # HTTP request logging
    logging.getLogger("uvicorn.access").setLevel(
        logging.INFO if config.DEBUG else logging.WARNING
    )

    # Application-specific loggers
    logging.getLogger("mcp_server").setLevel(logging.INFO)
    logging.getLogger("chat_service").setLevel(logging.INFO)
    logging.getLogger("task_service").setLevel(logging.INFO)
    logging.getLogger("auth_service").setLevel(logging.INFO)


def get_logger(name: str) -> logging.Logger:
    """Get a logger with the specified name.

    Args:
        name: Name of the logger

    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)
    return logger


# Create a logger factory
logger_factory = get_logger