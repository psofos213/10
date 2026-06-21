"""Modal for collecting customer order details."""
from __future__ import annotations

import discord

from embeds import shop_embeds
from utils.logger import logger


class OrderFormModal(discord.ui.Modal, title="Στοιχεία Παραγγελίας"):
    package = discord.ui.TextInput(
        label="Ποιο πακέτο θέλετε;", placeholder="π.χ. Ultras Side", required=True
    )
    full_name = discord.ui.TextInput(
        label="Ονοματεπώνυμο", placeholder="Γιάννης Παπαδόπουλος", required=True
    )
    phone = discord.ui.TextInput(
        label="Τηλέφωνο Επικοινωνίας",
        placeholder="69XXXXXXXX",
        min_length=10,
        max_length=15,
        required=True,
    )
    address = discord.ui.TextInput(
        label="Διεύθυνση, Πόλη & Τ.Κ.",
        placeholder="π.χ. Μενελάου 14, Αθήνα, 12134",
        required=True,
    )
    coupon = discord.ui.TextInput(
        label="Εκπτωτικό Κουπόνι (Προαιρετικό)",
        placeholder="π.χ. GATE21",
        required=False,
        max_length=20,
    )

    async def on_submit(self, interaction: discord.Interaction):
        bot = interaction.client
        store = bot.store

        await store.orders.create(
            channel_id=interaction.channel.id,
            user_id=interaction.user.id,
            user_mention=interaction.user.mention,
            package=self.package.value,
            full_name=self.full_name.value,
            phone=self.phone.value,
            address=self.address.value,
        )

        coupon_value = self.coupon.value.strip() if self.coupon.value else ""
        if coupon_value:
            await store.orders.update_field(interaction.channel.id, "used_coupon", coupon_value)

        logger.info(
            f"New order created by {interaction.user} ({interaction.user.id}) "
            f"in channel {interaction.channel.id}"
        )

        # Lazy import to avoid circular import between modals and views
        from views.payment_view import PaymentMethodView

        await interaction.response.send_message(
            embed=shop_embeds.payment_method_embed(),
            view=PaymentMethodView(target_user_id=interaction.user.id),
        )
