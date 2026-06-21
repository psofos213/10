"""Owner/admin maintenance tools: manual backups, transcript export."""
from __future__ import annotations

import io

import discord
from discord import app_commands
from discord.ext import commands

from utils.backup import create_backup, prune_old_backups
from utils.logger import logger
from utils.permissions import require_admin, require_owner


class MaintenanceCommands(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @app_commands.command(name="backup_now", description="Δημιουργεί άμεσο αντίγραφο ασφαλείας της βάσης δεδομένων.")
    @require_owner()
    async def backup_now(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)
        try:
            backup_path = create_backup()
            prune_old_backups()
        except OSError as e:
            logger.error(f"Manual backup failed: {e}")
            await interaction.followup.send("❌ Το backup απέτυχε. Δες τα logs.", ephemeral=True)
            return

        await self.bot.store.admin_logs.log(
            interaction.user.id, str(interaction.user), "Manual backup", backup_path.name
        )
        await interaction.followup.send(f"💾 Backup ολοκληρώθηκε: `{backup_path.name}`", ephemeral=True)

    @app_commands.command(name="transcript", description="Εξάγει το ιστορικό μηνυμάτων αυτού του καναλιού.")
    @require_admin()
    async def transcript(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)

        lines = []
        async for message in interaction.channel.history(limit=500, oldest_first=True):
            timestamp = message.created_at.strftime("%Y-%m-%d %H:%M:%S")
            content = message.content or "[embed/attachment]"
            lines.append(f"[{timestamp}] {message.author}: {content}")

        transcript_text = "\n".join(lines) if lines else "(no messages)"

        order = await self.bot.store.orders.get(interaction.channel.id)
        await self.bot.store.transcripts.save(
            channel_id=interaction.channel.id,
            content=transcript_text,
            order_number=order.order_number if order else None,
        )

        file_buffer = io.BytesIO(transcript_text.encode("utf-8"))
        discord_file = discord.File(file_buffer, filename=f"transcript-{interaction.channel.id}.txt")
        await interaction.followup.send("📄 Transcript saved & exported:", file=discord_file, ephemeral=True)


async def setup(bot: commands.Bot):
    await bot.add_cog(MaintenanceCommands(bot))
