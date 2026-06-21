"""Coupon creation and deactivation."""
from __future__ import annotations

import discord
from discord import app_commands
from discord.ext import commands

from config.settings import settings
from utils.permissions import require_admin


class CouponCommands(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @app_commands.command(name="create_coupon", description="Δημιουργεί ένα νέο εκπτωτικό κουπόνι.")
    @require_admin()
    async def create_coupon(self, interaction: discord.Interaction, κωδικός: str, ποσοστό_έκπτωσης: int):
        if not 1 <= ποσοστό_έκπτωσης <= 100:
            await interaction.response.send_message(
                "❌ Το ποσοστό έκπτωσης πρέπει να είναι μεταξύ 1 και 100!", ephemeral=True
            )
            return

        code_upper = κωδικός.upper().strip()
        if await self.bot.store.coupons.exists(code_upper):
            await interaction.response.send_message(
                f"⚠️ Το κουπόνι `{code_upper}` υπάρχει ήδη. Απενεργοποίησέ το πρώτα με `/delete_coupon`.",
                ephemeral=True,
            )
            return

        await self.bot.store.coupons.create(code_upper, ποσοστό_έκπτωσης, interaction.user.id)
        await self.bot.store.admin_logs.log(
            interaction.user.id, str(interaction.user), "Created coupon",
            f"{code_upper} ({ποσοστό_έκπτωσης}%)",
        )

        await interaction.response.send_message(
            f"✅ Το κουπόνι `{code_upper}` δημιουργήθηκε! Έκπτωση: **{ποσοστό_έκπτωσης}%**", ephemeral=True
        )

        logs_channel = interaction.guild.get_channel(settings.logs_channel_id)
        if logs_channel:
            await logs_channel.send(
                f"🏷️ Ο Διαχειριστής {interaction.user.mention} δημιούργησε το κουπόνι "
                f"`{code_upper}` ({ποσοστό_έκπτωσης}% έκπτωση)."
            )

    @app_commands.command(name="delete_coupon", description="Απενεργοποιεί ένα υπάρχον κουπόνι.")
    @require_admin()
    async def delete_coupon(self, interaction: discord.Interaction, κωδικός: str):
        deactivated = await self.bot.store.coupons.deactivate(κωδικός)
        if not deactivated:
            await interaction.response.send_message(f"❌ Δεν βρέθηκε το κουπόνι `{κωδικός}`.", ephemeral=True)
            return

        await self.bot.store.admin_logs.log(
            interaction.user.id, str(interaction.user), "Deactivated coupon", κωδικός.upper()
        )
        await interaction.response.send_message(f"🗑️ Το κουπόνι `{κωδικός.upper()}` απενεργοποιήθηκε.", ephemeral=True)


async def setup(bot: commands.Bot):
    await bot.add_cog(CouponCommands(bot))
