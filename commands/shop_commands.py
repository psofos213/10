"""Customer-facing setup command: posts the main shop panel."""
from __future__ import annotations

import discord
from discord import app_commands
from discord.ext import commands

from embeds import shop_embeds
from utils.permissions import require_admin
from views.ticket_panel_view import TicketView


class ShopCommands(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @app_commands.command(
        name="setup_ticket", description="Δημιουργεί το γενικό πάνελ αγοράς με dropdown menu."
    )
    @require_admin()
    async def setup_ticket(self, interaction: discord.Interaction):
        msg = await interaction.channel.send(embed=shop_embeds.shop_panel_embed(), view=TicketView())
        await self.bot.store.panels.save(
            message_id=msg.id, package_name="Γενική Παραγγελία", stock=999, price=0
        )
        await interaction.response.send_message(
            "✅ Το Ticket Panel δημιουργήθηκε με επιτυχία!", ephemeral=True
        )


async def setup(bot: commands.Bot):
    await bot.add_cog(ShopCommands(bot))
