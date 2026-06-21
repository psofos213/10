"""Modal for admins to enter courier/tracking details when shipping an order."""
from __future__ import annotations

import asyncio

import discord

from config.settings import settings
from embeds import shop_embeds
from utils.logger import logger
from views.feedback_view import FeedbackStarsView


class CourierModal(discord.ui.Modal, title="Στοιχεία Αποστολής Courier"):
    courier_name = discord.ui.TextInput(
        label="Μεταφορική (π.χ. Box Now, ACS)", placeholder="Box Now", required=True
    )
    tracking_code = discord.ui.TextInput(
        label="Κωδικός Δέματος / Tracking", placeholder="π.χ. 9483029482", required=True
    )

    def __init__(self, user_channel_id: int, admin_channel_id: int):
        super().__init__()
        self.user_channel_id = user_channel_id
        self.admin_channel_id = admin_channel_id

    async def on_submit(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)
        bot = interaction.client
        store = bot.store

        order = await store.orders.get(self.user_channel_id)
        if not order:
            await interaction.followup.send("❌ Order not found.", ephemeral=True)
            return

        courier_text = self.courier_name.value
        tracking_text = self.tracking_code.value

        await store.orders.update_field(self.user_channel_id, "status", "Απεστάλη")
        await store.orders.update_field(self.user_channel_id, "courier_name", courier_text)
        await store.orders.update_field(self.user_channel_id, "tracking_code", tracking_text)
        await store.orders.update_field(self.user_channel_id, "shipped_at", discord.utils.utcnow().isoformat())

        # Only decrease stock for the package actually ordered (fixes original bug
        # where ALL panels lost stock on any shipment).
        await store.panels.decrease_stock_for_package(order.package)

        await store.admin_logs.log(
            actor_id=interaction.user.id,
            actor_name=str(interaction.user),
            action="Order shipped",
            details=f"Order #{order.order_number} via {courier_text} ({tracking_text})",
        )

        logs_channel = interaction.guild.get_channel(settings.logs_channel_id)
        if logs_channel:
            log_embed = discord.Embed(
                title=f"✅ ΟΛΟΚΛΗΡΩΘΗΚΕ Η ΠΑΡΑΓΓΕΛΙΑ #{order.order_number}",
                color=discord.Color.green(),
            )
            log_embed.add_field(name="👤 Πελάτης", value=order.user_mention, inline=True)
            log_embed.add_field(name="📦 Πακέτο", value=order.package, inline=True)
            log_embed.add_field(
                name="🚚 Courier", value=f"{courier_text} (`{tracking_text}`)", inline=False
            )
            if order.tip > 0:
                log_embed.add_field(name="🎁 Tip", value=f"**{order.tip:.2f}€**", inline=True)
            await logs_channel.send(embed=log_embed)

        user_channel = interaction.guild.get_channel(self.user_channel_id)
        if user_channel:
            await user_channel.send(
                embed=shop_embeds.shipped_feedback_embed(courier_text, tracking_text),
                view=FeedbackStarsView(),
            )

        await interaction.followup.send("✅ Η παραγγελία ολοκληρώθηκε επιτυχώς!", ephemeral=True)

        try:
            user = await interaction.client.fetch_user(order.user_id)
            await user.send(
                f"🚚 Η παραγγελία σας #{order.order_number} απεστάλη!\n"
                f"📦 Μεταφορική: {courier_text}\n🔑 Tracking: `{tracking_text}`"
            )
        except discord.HTTPException as e:
            logger.warning(f"Could not DM user {order.user_id} about shipment: {e}")

        delay = settings.channel_auto_delete_seconds
        await asyncio.sleep(delay)

        for channel in (user_channel, interaction.guild.get_channel(self.admin_channel_id)):
            if channel:
                try:
                    await channel.delete()
                except discord.HTTPException as e:
                    logger.warning(f"Failed to delete channel {channel.id}: {e}")
