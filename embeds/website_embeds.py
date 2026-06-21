"""Embed + view builders for the redesigned /website command."""
from __future__ import annotations

import time

import discord

from config.settings import settings
from embeds import colors

BOT_VERSION = "2.0.0"
_start_time = time.monotonic()


def get_uptime_string() -> str:
    seconds = int(time.monotonic() - _start_time)
    days, seconds = divmod(seconds, 86400)
    hours, seconds = divmod(seconds, 3600)
    minutes, seconds = divmod(seconds, 60)
    parts = []
    if days:
        parts.append(f"{days}d")
    if hours:
        parts.append(f"{hours}h")
    parts.append(f"{minutes}m")
    return " ".join(parts)


def website_panel_embed(latency_ms: float, status_text: str, status_emoji: str) -> discord.Embed:
    embed = discord.Embed(
        title="🌐 StickerShop — Official Website",
        description=f"Visit our store at **[{settings.website_url.replace('https://', '')}]({settings.website_url})**",
        color=colors.PRIMARY,
    )
    embed.add_field(name="📡 Website Status", value=f"{status_emoji} {status_text}", inline=True)
    embed.add_field(name="🏓 Bot Ping", value=f"`{latency_ms:.0f}ms`", inline=True)
    embed.add_field(name="⏱️ Uptime", value=get_uptime_string(), inline=True)
    embed.add_field(name="🏷️ Version", value=f"`v{BOT_VERSION}`", inline=True)
    embed.set_footer(text="StickerShop Bot • Powered by discord.py")
    return embed


def website_view() -> discord.ui.View:
    view = discord.ui.View(timeout=None)
    view.add_item(
        discord.ui.Button(
            label="Visit Website", style=discord.ButtonStyle.link, url=settings.website_url, emoji="🌐"
        )
    )
    return view
