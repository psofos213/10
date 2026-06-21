"""Modernized /website command: status, ping, uptime, version, all in one embed."""
from __future__ import annotations

import discord
from discord import app_commands
from discord.ext import commands

from config.settings import settings
from embeds import website_embeds
from utils.http import check_url_status


class WebsiteCommands(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @app_commands.command(name="website", description="Εμφανίζει πληροφορίες για το website και την κατάσταση του bot.")
    async def website(self, interaction: discord.Interaction):
        await interaction.response.defer()

        is_up, status_code = await check_url_status(settings.website_status_url)
        if is_up:
            status_text, status_emoji = "Online", "🟢"
        elif status_code is not None:
            status_text, status_emoji = f"Issues (HTTP {status_code})", "🟡"
        else:
            status_text, status_emoji = "Offline / Unreachable", "🔴"

        latency_ms = self.bot.latency * 1000
        embed = website_embeds.website_panel_embed(latency_ms, status_text, status_emoji)
        await interaction.followup.send(embed=embed, view=website_embeds.website_view())


async def setup(bot: commands.Bot):
    await bot.add_cog(WebsiteCommands(bot))
