"""Main shop entry panel: dropdown for starting a purchase or viewing FAQ."""
from __future__ import annotations

import discord

from embeds import shop_embeds
from utils.logger import logger


class TicketDropdown(discord.ui.Select):
    def __init__(self):
        options = [
            discord.SelectOption(
                label="Αγορά Stickers",
                description="Ξεκινήστε την παραγγελία σας εδώ!",
                emoji="🛒",
                value="purchase",
            ),
            discord.SelectOption(
                label="Βοήθεια / FAQ",
                description="Συχνές ερωτήσεις και υποστήριξη.",
                emoji="❓",
                value="help",
            ),
        ]
        super().__init__(
            placeholder="Επιλέξτε μια ενέργεια...",
            min_values=1,
            max_values=1,
            options=options,
            custom_id="ticket_dropdown",
        )

    async def callback(self, interaction: discord.Interaction):
        if self.values[0] == "purchase":
            await self._handle_purchase(interaction)
        elif self.values[0] == "help":
            await interaction.response.send_message(embed=shop_embeds.faq_embed(), ephemeral=True)

    async def _handle_purchase(self, interaction: discord.Interaction):
        bot = interaction.client
        store = bot.store

        panel = await store.panels.get(interaction.message.id)
        if panel and panel.stock <= 0:
            await interaction.response.send_message(
                "❌ Δυστυχώς το προϊόν έχει εξαντληθεί!", ephemeral=True
            )
            return

        guild = interaction.guild
        user = interaction.user

        overwrites = {
            guild.default_role: discord.PermissionOverwrite(read_messages=False),
            user: discord.PermissionOverwrite(read_messages=True, send_messages=True),
            guild.me: discord.PermissionOverwrite(read_messages=True, send_messages=True),
        }

        try:
            channel = await guild.create_text_channel(name=f"παραγγελία-{user.name}", overwrites=overwrites)
        except discord.Forbidden:
            logger.error(f"Missing permissions to create order channel for {user}")
            await interaction.response.send_message(
                "❌ Δεν έχω δικαίωμα να δημιουργήσω κανάλι. Ενημερώστε έναν διαχειριστή.",
                ephemeral=True,
            )
            return
        except discord.HTTPException as e:
            logger.error(f"Failed to create order channel: {e}")
            await interaction.response.send_message(
                "❌ Κάτι πήγε στραβά κατά τη δημιουργία του καναλιού. Δοκιμάστε ξανά.",
                ephemeral=True,
            )
            return

        await interaction.response.send_message(
            f"✅ Το κανάλι της παραγγελίας σου δημιουργήθηκε: {channel.mention}", ephemeral=True
        )
        await channel.send(
            f"Καλωσήρθες {user.mention}! Πατήστε το κουμπί παρακάτω για να βάλετε τα στοιχεία της παραγγελίας σας.",
            view=OpenFormView(),
        )


class TicketView(discord.ui.View):
    """Persistent view (timeout=None) - re-registered via bot.add_view() on startup."""

    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(TicketDropdown())


class OpenFormView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(
        label="Συμπλήρωση Στοιχείων", emoji="📝",
        style=discord.ButtonStyle.primary, custom_id="open_modal_btn_persistent",
    )
    async def open_modal(self, interaction: discord.Interaction, button: discord.ui.Button):
        from modals.order_modal import OrderFormModal

        await interaction.response.send_modal(OrderFormModal())
