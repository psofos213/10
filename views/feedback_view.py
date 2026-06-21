"""Star-rating button view shown to customers after their order ships."""
from __future__ import annotations

import discord


class FeedbackStarsView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=120)

    async def _handle_stars(self, interaction: discord.Interaction, stars: int):
        from modals.feedback_modal import FeedbackCommentModal

        await interaction.response.send_modal(FeedbackCommentModal(stars=stars))

    @discord.ui.button(label="1", emoji="⭐", style=discord.ButtonStyle.danger)
    async def star1(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_stars(interaction, 1)

    @discord.ui.button(label="2", emoji="⭐", style=discord.ButtonStyle.secondary)
    async def star2(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_stars(interaction, 2)

    @discord.ui.button(label="3", emoji="⭐", style=discord.ButtonStyle.secondary)
    async def star3(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_stars(interaction, 3)

    @discord.ui.button(label="4", emoji="⭐", style=discord.ButtonStyle.primary)
    async def star4(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_stars(interaction, 4)

    @discord.ui.button(label="5", emoji="⭐", style=discord.ButtonStyle.success)
    async def star5(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_stars(interaction, 5)
