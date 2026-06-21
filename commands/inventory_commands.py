"""Inventory management: add/update/delete packages, view stock."""
from __future__ import annotations

import discord
from discord import app_commands
from discord.ext import commands

from embeds import admin_embeds
from utils.permissions import require_admin, require_support


async def package_autocomplete(interaction: discord.Interaction, current: str):
    store = interaction.client.store
    panels = await store.panels.search_names(current, limit=25)
    return [
        app_commands.Choice(name=f"{p.package_name} (Stock: {p.stock})", value=p.package_name)
        for p in panels
    ]


class InventoryCommands(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @app_commands.command(name="add_package", description="Προσθέτει ένα νέο πακέτο/προϊόν στο κατάστημα.")
    @require_admin()
    async def add_package(self, interaction: discord.Interaction, όνομα: str, τιμή: float, απόθεμα: int):
        # Packages are tracked via the panels table; admins create one without
        # needing to post a Discord panel message first by using a synthetic
        # negative message_id space (real panels use real message IDs).
        import time

        synthetic_id = -int(time.time() * 1000)  # negative = not a real Discord message
        await self.bot.store.panels.save(synthetic_id, όνομα, απόθεμα, τιμή)
        await self.bot.store.admin_logs.log(
            interaction.user.id, str(interaction.user), "Added package", f"{όνομα} - {τιμή}€ x{απόθεμα}"
        )
        await interaction.response.send_message(
            f"✅ Το πακέτο `{όνομα}` προστέθηκε! Τιμή: **{τιμή:.2f}€**, Απόθεμα: **{απόθεμα}**",
            ephemeral=True,
        )

    @app_commands.command(name="update_stock_team", description="Ενημερώνει ή εμφανίζει το απόθεμα ενός πακέτου.")
    @app_commands.autocomplete(πακέτο=package_autocomplete)
    @require_support()
    async def update_stock_team(
        self, interaction: discord.Interaction, πακέτο: str, νέο_απόθεμα: int = None
    ):
        panel = await self.bot.store.panels.get_by_package(πακέτο)
        if not panel:
            await interaction.response.send_message(f"❌ Δεν βρέθηκε το πακέτο `{πακέτο}`.", ephemeral=True)
            return

        if νέο_απόθεμα is None:
            await interaction.response.send_message(
                f"📊 **Απόθεμα:**\n📦 Πακέτο: `{πακέτο}`\n🔢 Stock: **{panel.stock} τεμάχια**",
                ephemeral=True,
            )
            return

        await self.bot.store.panels.set_stock(πακέτο, νέο_απόθεμα)
        await self.bot.store.admin_logs.log(
            interaction.user.id, str(interaction.user), "Updated stock", f"{πακέτο} -> {νέο_απόθεμα}"
        )
        await interaction.response.send_message(
            f"✅ Το απόθεμα για `{πακέτο}` άλλαξε σε **{νέο_απόθεμα}**!", ephemeral=True
        )

    @app_commands.command(name="delete_stock_team", description="Διαγράφει οριστικά ένα πακέτο από το σύστημα.")
    @app_commands.autocomplete(πακέτο=package_autocomplete)
    @require_admin()
    async def delete_stock_team(self, interaction: discord.Interaction, πακέτο: str):
        deleted = await self.bot.store.panels.delete_by_package(πακέτο)
        if not deleted:
            await interaction.response.send_message(f"❌ Δεν βρέθηκε το πακέτο `{πακέτο}`.", ephemeral=True)
            return

        await self.bot.store.admin_logs.log(
            interaction.user.id, str(interaction.user), "Deleted package", πακέτο
        )
        await interaction.response.send_message(f"🗑️ Το πακέτο `{πακέτο}` διαγράφηκε οριστικά!", ephemeral=True)

    @app_commands.command(name="inventory", description="Εμφανίζει όλο το απόθεμα προϊόντων.")
    @require_support()
    async def inventory(self, interaction: discord.Interaction):
        panels = await self.bot.store.panels.all()
        # Filter out the generic "no real product" panels created by /setup_ticket
        real_panels = [p for p in panels if p.package_name != "Γενική Παραγγελία"]
        await interaction.response.send_message(embed=admin_embeds.inventory_embed(real_panels), ephemeral=True)


async def setup(bot: commands.Bot):
    await bot.add_cog(InventoryCommands(bot))
