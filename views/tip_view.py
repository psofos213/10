"""Optional tip prompt shown to customers after payment confirmation."""
from __future__ import annotations

import discord


class UserTipSelectionView(discord.ui.View):
    def __init__(self, admin_channel_id: int):
        super().__init__(timeout=120)
        self.admin_channel_id = admin_channel_id

    @discord.ui.button(label="Προσθήκη Tip", emoji="🎁", style=discord.ButtonStyle.success)
    async def add_tip_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        from modals.tip_modal import TipModal

        await interaction.response.send_modal(
            TipModal(admin_channel_id=self.admin_channel_id, parent_view=self)
        )

    @discord.ui.button(label="Όχι, ευχαριστώ", emoji="❌", style=discord.ButtonStyle.secondary)
    async def no_tip_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.stop()
        await interaction.response.edit_message(
            content="✅ Προχωράμε στην προετοιμασία της αποστολής!", embed=None, view=None
        )
