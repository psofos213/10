"""Modal for customers to optionally add a tip after payment confirmation."""
from __future__ import annotations

import discord


class TipModal(discord.ui.Modal, title="🎁 Προσθήκη Φιλοδωρήματος"):
    amount = discord.ui.TextInput(
        label="Ποσό σε Ευρώ (€)", placeholder="π.χ. 2", min_length=1, max_length=6, required=True
    )

    def __init__(self, admin_channel_id: int, parent_view: discord.ui.View):
        super().__init__()
        self.admin_channel_id = admin_channel_id
        self.parent_view = parent_view

    async def on_submit(self, interaction: discord.Interaction):
        try:
            tip_value = float(self.amount.value.replace("€", "").replace(",", ".").strip())
            if tip_value < 0:
                raise ValueError
        except ValueError:
            await interaction.response.send_message(
                "❌ Παρακαλώ βάλε μόνο έναν έγκυρο αριθμό (π.χ. 2 ή 2.5)!", ephemeral=True
            )
            return

        bot = interaction.client
        await bot.store.orders.update_field(interaction.channel.id, "tip", tip_value)
        self.parent_view.stop()

        await interaction.response.edit_message(
            content=f"💖 Σε ευχαριστούμε πάρα πολύ για την υποστήριξη και το Tip των **{tip_value:.2f}€**!",
            embed=None,
            view=None,
        )

        admin_channel = interaction.guild.get_channel(self.admin_channel_id)
        if admin_channel:
            await admin_channel.send(f"💰 **Ο πελάτης πρόσθεσε Tip:** `+{tip_value:.2f}€`")
