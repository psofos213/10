"""Statistics, periodic reports, order search, and customer history."""
from __future__ import annotations

import discord
from discord import app_commands
from discord.ext import commands

from embeds import admin_embeds
from utils.permissions import require_support


class StatsCommands(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @app_commands.command(name="server_stats", description="Εμφανίζει τα στατιστικά πωλήσεων και κριτικών.")
    @require_support()
    async def server_stats(self, interaction: discord.Interaction):
        store = self.bot.store
        summary = await store.orders.stats_summary()
        avg_rating, review_count = await store.reviews.average_rating()
        total_stock = await store.panels.total_stock()

        await interaction.response.send_message(
            embed=admin_embeds.stats_embed(summary, avg_rating, review_count, total_stock),
            ephemeral=True,
        )

    @app_commands.command(name="report", description="Αναφορά πωλήσεων για συγκεκριμένη περίοδο.")
    @app_commands.choices(περίοδος=[
        app_commands.Choice(name="Ημερήσια", value="1"),
        app_commands.Choice(name="Εβδομαδιαία", value="7"),
        app_commands.Choice(name="Μηνιαία", value="30"),
    ])
    @require_support()
    async def report(self, interaction: discord.Interaction, περίοδος: app_commands.Choice[str]):
        days = int(περίοδος.value)
        data = await self.bot.store.orders.period_report(days)
        title_map = {"1": "📅 Ημερήσια Αναφορά", "7": "📅 Εβδομαδιαία Αναφορά", "30": "📅 Μηνιαία Αναφορά"}
        await interaction.response.send_message(
            embed=admin_embeds.period_report_embed(title_map[περίοδος.value], data), ephemeral=True
        )

    @app_commands.command(name="search_order", description="Αναζήτηση παραγγελιών με αριθμό, όνομα, τηλέφωνο ή πακέτο.")
    @require_support()
    async def search_order(self, interaction: discord.Interaction, αναζήτηση: str):
        orders = await self.bot.store.orders.search(query=αναζήτηση)
        await interaction.response.send_message(
            embed=admin_embeds.order_search_results_embed(orders), ephemeral=True
        )

    @app_commands.command(name="user_history", description="Εμφανίζει το ιστορικό παραγγελιών ενός χρήστη.")
    @require_support()
    async def user_history(self, interaction: discord.Interaction, χρήστης: discord.Member):
        store = self.bot.store
        orders = await store.orders.search_by_user(χρήστης.id)
        reviews = await store.reviews.for_user(χρήστης.id)

        await interaction.response.send_message(
            embed=admin_embeds.user_history_embed(χρήστης, orders, reviews), ephemeral=True
        )

    @app_commands.command(name="admin_logs", description="Εμφανίζει τις πρόσφατες ενέργειες διαχειριστών.")
    @require_support()
    async def admin_logs_cmd(self, interaction: discord.Interaction):
        logs = await self.bot.store.admin_logs.recent(limit=15)
        await interaction.response.send_message(embed=admin_embeds.admin_logs_embed(logs), ephemeral=True)


async def setup(bot: commands.Bot):
    await bot.add_cog(StatsCommands(bot))
