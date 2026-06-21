"""
Centralized configuration for the StickerShop bot.

Every secret and every server-specific value (token, channel IDs, owner ID,
role IDs, etc.) is loaded from environment variables / .env. Nothing
sensitive is hardcoded in source, so this file is safe to commit.

Usage:
    from config.settings import settings
    settings.token
    settings.owner_id
"""
from __future__ import annotations

import os
import sys
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def _fail(message: str) -> None:
    """Print a clear, actionable setup error and exit (instead of a raw traceback)."""
    print(f"\n[CONFIG ERROR] {message}\n", file=sys.stderr)
    sys.exit(1)


def _require_int(name: str) -> int:
    raw = os.getenv(name)
    if raw is None or not raw.strip():
        _fail(f"{name} is not set in .env")
    try:
        return int(raw)
    except ValueError:
        _fail(f"{name} must be an integer, got: {raw!r}")


def _optional_int(name: str, default: int = 0) -> int:
    raw = os.getenv(name)
    if raw is None or not raw.strip():
        return default
    try:
        return int(raw)
    except ValueError:
        _fail(f"{name} must be an integer, got: {raw!r}")


@dataclass(frozen=True)
class Settings:
    # Discord auth
    token: str

    # Channels / categories
    logs_channel_id: int
    orders_category_id: int
    reviews_channel_id: int
    backup_log_channel_id: int

    # Permissions
    owner_id: int
    support_role_id: int

    # Website
    website_url: str
    website_status_url: str

    # Misc
    channel_auto_delete_seconds: int
    backup_interval_hours: int
    debug: bool

    # Paths
    base_dir: Path
    db_path: Path
    backups_dir: Path


def load_settings() -> Settings:
    token = os.getenv("DISCORD_BOT_TOKEN")
    if not token or token == "your_bot_token_here":
        _fail(
            "DISCORD_BOT_TOKEN is not set. Copy .env.example to .env and fill in "
            "your real bot token from https://discord.com/developers/applications"
        )

    return Settings(
        token=token,
        logs_channel_id=_require_int("LOGS_CHANNEL_ID"),
        orders_category_id=_require_int("ORDERS_CATEGORY_ID"),
        reviews_channel_id=_require_int("REVIEWS_CHANNEL_ID"),
        backup_log_channel_id=_optional_int("BACKUP_LOG_CHANNEL_ID", 0),
        owner_id=_require_int("OWNER_ID"),
        support_role_id=_optional_int("SUPPORT_ROLE_ID", 0),
        website_url=os.getenv("WEBSITE_URL", "https://example.com"),
        website_status_url=os.getenv("WEBSITE_STATUS_URL", "https://example.com/status"),
        channel_auto_delete_seconds=_optional_int("CHANNEL_AUTO_DELETE_SECONDS", 45),
        backup_interval_hours=_optional_int("BACKUP_INTERVAL_HOURS", 24),
        debug=os.getenv("DEBUG", "False").lower() == "true",
        base_dir=BASE_DIR,
        db_path=BASE_DIR / "data" / "stickershop.db",
        backups_dir=BASE_DIR / "backups",
    )


settings = load_settings()
