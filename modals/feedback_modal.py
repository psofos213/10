"""Modal for collecting a written review comment after a star rating is chosen."""
from __future__ import annotations

import discord

from config.settings import settings
from embeds import colors


class FeedbackCommentModal(discord.ui.Modal, title="Γράψτε την κριτική σας"):
    comment = discord.ui.TextInput(
        label="Σχόλια / Εντυπώσεις",
        style=discord.TextStyle.long,
        placeholder="Γράψτε εδώ τις εντυπώσεις σας...",
        required=True,
        max_length=500,
    )

    def __init__(self, stars: int):
        super().__init__()
        self.stars = stars

    async def on_submit(self, interaction: discord.Interaction):
        bot = interaction.client
        cleaned = self.comment.value.strip()

        await bot.store.reviews.create(
            user_id=interaction.user.id,
            user_name=interaction.user.name,
            stars=self.stars,
            comment=cleaned,
        )

        stars_string = "⭐" * self.stars
        review_embed = discord.Embed(
            title="🎯 Νέα Κριτική Καταστήματος!",
            color=colors.SUCCESS if self.stars >= 4 else colors.WARNING,
            description=(
                f"**Από:** `{interaction.user.name}`\n"
                f"**Βαθμολογία:** {stars_string} ({self.stars}/5)\n\n"
                f"💬 **Σχόλιο:**\n```{cleaned}```"
            ),
        )

        reviews_channel = interaction.guild.get_channel(settings.reviews_channel_id)
        if reviews_channel:
            await reviews_channel.send(embed=review_embed)

        await interaction.response.send_message(
            "💖 Ευχαριστούμε πολύ για την κριτική σας!", ephemeral=True
        )
