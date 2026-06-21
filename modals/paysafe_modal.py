"""Modal for entering a PaySafe payment code."""
from __future__ import annotations

from typing import Callable

import discord


class PaySafeModal(discord.ui.Modal, title="Εισαγωγή Κωδικού PaySafe"):
    code = discord.ui.TextInput(
        label="16-ψήφιος Κωδικός PaySafe",
        placeholder="0000-0000-0000-0000",
        min_length=16,
        max_length=19,
        required=True,
    )

    def __init__(self, on_submit_callback: Callable):
        super().__init__()
        self.on_submit_callback = on_submit_callback

    async def on_submit(self, interaction: discord.Interaction):
        bot = interaction.client
        await bot.store.orders.update_field(interaction.channel.id, "paysafe_code", self.code.value)
        await self.on_submit_callback(interaction, "PaySafe")
