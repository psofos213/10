"""Automated periodic database backups."""
from __future__ import annotations

import shutil
from datetime import datetime
from pathlib import Path

import discord

from config.settings import settings
from utils.logger import logger


def create_backup() -> Path:
    """Copy the live SQLite file to backups/ with a timestamped name."""
    settings.backups_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    backup_path = settings.backups_dir / f"stickershop_{timestamp}.db"
    shutil.copy2(settings.db_path, backup_path)
    logger.info(f"Database backup created: {backup_path}")
    return backup_path


def prune_old_backups(keep: int = 14) -> None:
    """Keep only the most recent N backups to avoid unbounded disk usage."""
    backups = sorted(settings.backups_dir.glob("stickershop_*.db"), reverse=True)
    for old_backup in backups[keep:]:
        old_backup.unlink(missing_ok=True)
        logger.info(f"Pruned old backup: {old_backup.name}")


async def run_backup_and_notify(bot: discord.Client) -> None:
    try:
        backup_path = create_backup()
        prune_old_backups()
    except OSError as e:
        logger.error(f"Backup failed: {e}")
        return

    if settings.backup_log_channel_id:
        channel = bot.get_channel(settings.backup_log_channel_id)
        if channel:
            size_kb = backup_path.stat().st_size / 1024
            await channel.send(
                f"💾 Automatic backup completed: `{backup_path.name}` ({size_kb:.1f} KB)"
            )
