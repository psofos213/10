"""Centralized logging configuration for the bot."""
import logging
import sys

from config.settings import settings


def setup_logging() -> logging.Logger:
    logger = logging.getLogger("stickershop_bot")
    logger.setLevel(logging.DEBUG if settings.debug else logging.INFO)

    if logger.handlers:
        return logger  # already configured, avoid duplicate handlers on reload

    handler = logging.StreamHandler(sys.stdout)
    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    handler.setFormatter(formatter)
    logger.addHandler(handler)

    logging.getLogger("discord").setLevel(logging.WARNING)
    logging.getLogger("discord.http").setLevel(logging.WARNING)

    return logger


logger = setup_logging()
