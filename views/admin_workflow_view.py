"""Admin-facing workflow buttons attached to each order's admin channel."""
from __future__ import annotations

import asyncio

import discord

from config.settings import settings
from embeds import shop_embeds
from utils.logger import logger
from utils.permissions import check_admin_interaction


class AdminWorkflowView(discord.ui.View):
    def __init__(self, target_user_id: int, user_channel_id: int):
        super().__init__(timeout=None)
        self.target_user_id = target_user_id
        self.user_channel_id = user_channel_id

    @discord.ui.button(label="Επιβεβαίωση Πληρωμής", emoji="✅", style=discord.ButtonStyle.success)
    async def confirm_payment(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not await check_admin_interaction(interaction):
            return

        bot = interaction.client
        store = bot.store

        await store.orders.update_field(
            self.user_channel_id, "status", "Η πληρωμή ελήφθη - Ετοιμάζεται"
        )
        order = await store.orders.get(self.user_channel_id)
        await store.admin_logs.log(
            actor_id=interaction.user.id,
            actor_name=str(interaction.user),
            action="Confirmed payment",
            details=f"Order #{order.order_number}" if order else "",
        )

        embed = shop_embeds.payment_confirmed_embed()
        button.disabled = True
        await interaction.response.edit_message(embed=embed, view=self)

        user_channel = interaction.guild.get_channel(self.user_channel_id)
        if user_channel:
            from views.tip_view import UserTipSelectionView

            await user_channel.send(
                embed=shop_embeds.tip_prompt_embed(),
                view=UserTipSelectionView(admin_channel_id=interaction.channel.id),
            )

    @discord.ui.button(label="Καταχώρηση Αποστολής", emoji="🚚", style=discord.ButtonStyle.primary)
    async def ship_order(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not await check_admin_interaction(interaction):
            return

        from modals.courier_modal import CourierModal

        await interaction.response.send_modal(
            CourierModal(user_channel_id=self.user_channel_id, admin_channel_id=interaction.channel.id)
        )

    @discord.ui.button(label="Ακύρωση Παραγγελίας", emoji="❌", style=discord.ButtonStyle.danger)
    async def cancel_order(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not await check_admin_interaction(interaction):
            return

        bot = interaction.client
        store = bot.store

        await store.orders.update_field(self.user_channel_id, "status", "Ακυρώθηκε")
        order = await store.orders.get(self.user_channel_id)
        await store.admin_logs.log(
            actor_id=interaction.user.id,
            actor_name=str(interaction.user),
            action="Canceled order",
            details=f"Order #{order.order_number}" if order else "",
        )
        self.stop()

        await interaction.response.send_message("❌ Η παραγγελία ακυρώθηκε. Διαγραφή...", ephemeral=True)

        user_channel = interaction.guild.get_channel(self.user_channel_id)
        if user_channel:
            await user_channel.send(embed=shop_embeds.order_canceled_embed())

        await asyncio.sleep(5)

        for channel in (user_channel, interaction.channel):
            if channel:
                try:
                    await channel.delete()
                except discord.HTTPException as e:
                    logger.warning(f"Failed to delete channel {channel.id}: {e}")
