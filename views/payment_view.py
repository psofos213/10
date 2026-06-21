"""Payment method selection view, shown after the order form is submitted."""
from __future__ import annotations

import discord

from config.settings import settings
from embeds import shop_embeds
from utils.logger import logger


class PaymentMethodView(discord.ui.View):
    def __init__(self, target_user_id: int):
        super().__init__(timeout=None)
        self.target_user_id = target_user_id

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user.id != self.target_user_id:
            await interaction.response.send_message(
                "❌ Αυτή η παραγγελία δεν σου ανήκει.", ephemeral=True
            )
            return False
        return True

    async def process_payment_selection(self, interaction: discord.Interaction, method: str):
        bot = interaction.client
        store = bot.store

        await store.orders.update_field(interaction.channel.id, "payment_method", method)
        await store.orders.update_field(
            interaction.channel.id, "status", "⏳ Εκκρεμεί έλεγχος πληρωμής"
        )

        order = await store.orders.get(interaction.channel.id)
        guild = interaction.guild

        admin_role = discord.utils.get(guild.roles, permissions=discord.Permissions(administrator=True))
        owner_member = guild.get_member(settings.owner_id)
        support_role = guild.get_role(settings.support_role_id) if settings.support_role_id else None

        overwrites = {
            guild.default_role: discord.PermissionOverwrite(read_messages=False),
            guild.me: discord.PermissionOverwrite(read_messages=True, send_messages=True),
        }
        if admin_role:
            overwrites[admin_role] = discord.PermissionOverwrite(read_messages=True, send_messages=True)
        if support_role:
            overwrites[support_role] = discord.PermissionOverwrite(read_messages=True, send_messages=True)
        if owner_member:
            overwrites[owner_member] = discord.PermissionOverwrite(read_messages=True, send_messages=True)

        category = guild.get_channel(settings.orders_category_id)
        try:
            admin_channel = await guild.create_text_channel(
                name=f"order-{order.order_number}", category=category, overwrites=overwrites
            )
        except discord.HTTPException as e:
            logger.error(f"Failed to create admin order channel: {e}")
            await interaction.response.send_message(
                "❌ Κάτι πήγε στραβά. Ενημερώστε έναν διαχειριστή.", ephemeral=True
            )
            return

        await store.orders.update_field(interaction.channel.id, "admin_channel_id", admin_channel.id)

        # Calculate discount/final price
        discount = await store.coupons.get_discount(order.used_coupon)
        panel = await store.panels.get_by_package(order.package)
        base_price = panel.price if panel else 0.0

        final_price = base_price
        if discount > 0 and base_price > 0:
            final_price = base_price - (base_price * discount / 100)
        await store.orders.update_field(interaction.channel.id, "final_price", final_price)

        order = await store.orders.get(interaction.channel.id)  # refresh with updated fields

        # Lazy import to avoid circular import
        from views.admin_workflow_view import AdminWorkflowView

        await admin_channel.send(
            content=f"🔔 **Νέα Παραγγελία #{order.order_number} εκκρεμεί για έλεγχο!** ||@everyone||",
            embed=shop_embeds.admin_order_embed(order, discount, final_price),
            view=AdminWorkflowView(target_user_id=self.target_user_id, user_channel_id=interaction.channel.id),
        )

        await interaction.response.edit_message(
            embed=shop_embeds.order_submitted_embed(method), view=None
        )

        if method == "PayPal":
            await interaction.channel.send("ℹ️ **PayPal:** Παρακαλώ περιμένετε τον Admin να σας στείλει το Link εδώ.")
        elif method == "Bank Transfer":
            await interaction.channel.send("ℹ️ **Τραπεζική Μεταφορά:** Παρακαλώ περιμένετε τον Admin να σας στείλει το IBAN.")

    @discord.ui.button(label="PayPal", emoji="🅿️", style=discord.ButtonStyle.primary)
    async def paypal_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.process_payment_selection(interaction, "PayPal")

    @discord.ui.button(label="PaySafe", emoji="💙", style=discord.ButtonStyle.primary)
    async def paysafe_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        from modals.paysafe_modal import PaySafeModal

        await interaction.response.send_modal(PaySafeModal(self.process_payment_selection))

    @discord.ui.button(label="Τραπεζική Μεταφορά", emoji="🏦", style=discord.ButtonStyle.primary)
    async def bank_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.process_payment_selection(interaction, "Bank Transfer")
