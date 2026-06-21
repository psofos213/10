"""Shared aiohttp ClientSession, replacing the blocking `requests` library.

A single session is created at bot startup and reused for all HTTP calls
(connection pooling), then closed cleanly at shutdown.
"""
from __future__ import annotations

import aiohttp

from utils.logger import logger

_session: aiohttp.ClientSession | None = None


async def start_session() -> None:
    global _session
    _session = aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=8))
    logger.info("aiohttp session started")


async def close_session() -> None:
    global _session
    if _session and not _session.closed:
        await _session.close()
        logger.info("aiohttp session closed")


def get_session() -> aiohttp.ClientSession:
    if _session is None:
        raise RuntimeError("HTTP session not started. Call start_session() first.")
    return _session


async def check_url_status(url: str) -> tuple[bool, int | None]:
    """Returns (is_up, status_code). is_up is False on timeout/connection error."""
    try:
        async with get_session().get(url) as response:
            return response.status == 200, response.status
    except (aiohttp.ClientError, TimeoutError) as e:
        logger.warning(f"Website status check failed for {url}: {e}")
        return False, None
