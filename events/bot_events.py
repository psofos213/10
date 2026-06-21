"""Core bot lifecycle events: startup, error handling, persistent views, backup loop."""
from __future__ import annotations

import discord
from discord import app_commands
from discord.ext import commands, tasks

from config.settings import settings
from utils.backup import run_backup_and_notify
from utils.logger import logger
from utils.permissions import PermissionError
from views.ticket_panel_view import OpenFormView, TicketView


class BotEvents(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.backup_loop.change_interval(hours=settings.backup_interval_hours)

    async def cog_load(self):
        # Persistent views (timeout=None) must be re-registered on every restart,
        # or buttons/dropdowns on old messages stop responding after a bot reboot.
        self.bot.add_view(TicketView())
        self.bot.add_view(OpenFormView())
        self.backup_loop.start()

    def cog_unload(self):
        self.backup_loop.cancel()

    @commands.Cog.listener()
    async def on_ready(self):
        logger.info(f"✅ Bot online as {self.bot.user.name} (ID: {self.bot.user.id})")
        logger.info(f"Connected to {len(self.bot.guilds)} guild(s)")

    @tasks.loop(hours=24)  # actual interval set from settings in __init__
    async def backup_loop(self):
        await run_backup_and_notify(self.bot)

    @backup_loop.before_loop
    async def before_backup_loop(self):
        await self.bot.wait_until_ready()


async def setup(bot: commands.Bot):
    await bot.add_cog(BotEvents(bot))

    @bot.tree.error
    async def on_app_command_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
        if isinstance(error, PermissionError):
            await interaction.response.send_message(
                f"❌ Χρειάζεσαι δικαιώματα **{error.required_tier}** για αυτή την εντολή.",
                ephemeral=True,
            )
        elif isinstance(error, app_commands.errors.MissingPermissions):
            await interaction.response.send_message("❌ Δεν έχεις τα απαραίτητα δικαιώματα.", ephemeral=True)
        else:
            logger.error(f"Unhandled app command error: {error}", exc_info=error)
            if interaction.response.is_done():
                await interaction.followup.send("❌ Παρουσιάστηκε ένα απρόσμενο σφάλμα.", ephemeral=True)
            else:
                await interaction.response.send_message("❌ Παρουσιάστηκε ένα απρόσμενο σφάλμα.", ephemeral=True)
