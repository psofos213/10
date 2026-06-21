"""
StickerShop Discord Bot - Entry Point

Run with: python main.py
Requires a configured .env file (copy .env.example to .env first).
"""
from __future__ import annotations

import asyncio

import discord
from discord.ext import commands

from config.settings import settings
from database.store import Store
from utils import http
from utils.logger import logger

EXTENSIONS = [
    "events.bot_events",
    "commands.shop_commands",
    "commands.inventory_commands",
    "commands.coupon_commands",
    "commands.stats_commands",
    "commands.website_commands",
    "commands.maintenance_commands",
]


class StickerShopBot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True
        intents.guilds = True
        intents.members = True  # needed for role-based Support permission checks

        super().__init__(command_prefix="!", intents=intents)
        self.store = Store()

    async def setup_hook(self):
        await self.store.connect()
        await http.start_session()

        for extension in EXTENSIONS:
            try:
                await self.load_extension(extension)
                logger.info(f"Loaded extension: {extension}")
            except Exception as e:
                logger.error(f"Failed to load extension {extension}: {e}", exc_info=e)

        await self.tree.sync()
        logger.info("Slash commands synced")

    async def close(self):
        await http.close_session()
        await self.store.close()
        await super().close()


async def main():
    bot = StickerShopBot()
    try:
        await bot.start(settings.token)
    except discord.LoginFailure:
        logger.error("Login failed: invalid DISCORD_BOT_TOKEN. Check your .env file.")
    except KeyboardInterrupt:
        pass
    finally:
        if not bot.is_closed():
            await bot.close()


if __name__ == "__main__":
    asyncio.run(main())
