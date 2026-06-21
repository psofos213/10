"""Embed builders for admin-facing tools: stats, reports, user history, logs."""
from __future__ import annotations

from typing import List

import discord

from database.models import Order, Review
from embeds import colors


def stats_embed(summary: dict, avg_rating: float, review_count: int, total_stock: int) -> discord.Embed:
    embed = discord.Embed(title="📊 Στατιστικά Καταστήματος", color=colors.GOLD)
    embed.add_field(
        name="💰 Συνολικά Έσοδα", value=f"**{summary['total_revenue']:.2f}€**", inline=True
    )
    embed.add_field(
        name="📦 Ολοκληρωμένες", value=f"**{summary['completed_orders']}**", inline=True
    )
    embed.add_field(
        name="❌ Ακυρωμένες", value=f"**{summary['canceled_orders']}**", inline=True
    )
    embed.add_field(
        name="⭐ Μέσος Όρος Κριτικών",
        value=f"**{avg_rating:.1f}/5** ({review_count} κριτικές)",
        inline=False,
    )
    embed.add_field(name="🔢 Συνολικό Stock", value=f"**{total_stock} τεμάχια**", inline=True)
    return embed


def period_report_embed(title: str, report: dict) -> discord.Embed:
    embed = discord.Embed(title=title, color=colors.INFO)
    embed.add_field(name="📦 Παραγγελίες", value=f"**{report['orders_count']}**", inline=True)
    embed.add_field(
        name="💰 Έσοδα Προϊόντων", value=f"**{report['product_revenue']:.2f}€**", inline=True
    )
    embed.add_field(name="🎁 Tips", value=f"**{report['tip_revenue']:.2f}€**", inline=True)
    embed.add_field(
        name="Σύνολο", value=f"**{report['total_revenue']:.2f}€**", inline=False
    )
    return embed


def user_history_embed(member: discord.Member, orders: List[Order], reviews: List[Review]) -> discord.Embed:
    completed = [o for o in orders if o.status == "Απεστάλη"]
    canceled = [o for o in orders if o.status == "Ακυρώθηκε"]
    packages = sorted({o.package for o in completed})

    embed = discord.Embed(title=f"🧾 Ιστορικό Πελάτη: {member.name}", color=colors.PRIMARY)
    embed.set_thumbnail(url=member.display_avatar.url)
    embed.add_field(
        name="📊 Στατιστικά Παραγγελιών",
        value=(
            f"• Συνολικές: **{len(orders)}**\n"
            f"• Ολοκληρωμένες: **{len(completed)}** ✅\n"
            f"• Ακυρωμένες: **{len(canceled)}** ❌"
        ),
        inline=False,
    )
    if packages:
        embed.add_field(name="📦 Έχει αγοράσει", value=f"`{', '.join(packages)}`", inline=False)

    if reviews:
        review_lines = [
            f"• {'⭐' * r.stars} ({r.created_at}): *\"{r.comment[:100]}\"*" for r in reviews[:5]
        ]
        review_text = "\n".join(review_lines)
    else:
        review_text = "*Δεν έχει αφήσει καμία κριτική ακόμα.*"

    embed.add_field(name=f"💬 Κριτικές ({len(reviews)})", value=review_text, inline=False)
    embed.set_footer(text=f"ID Χρήστη: {member.id}")
    return embed


def order_search_results_embed(orders: List[Order]) -> discord.Embed:
    if not orders:
        return discord.Embed(
            title="🔍 Αναζήτηση Παραγγελιών",
            description="Δεν βρέθηκαν παραγγελίες.",
            color=colors.NEUTRAL,
        )

    embed = discord.Embed(
        title="🔍 Αποτελέσματα Αναζήτησης", color=colors.INFO,
        description=f"Βρέθηκαν **{len(orders)}** παραγγελίες."
    )
    for order in orders[:10]:
        embed.add_field(
            name=f"#{order.order_number} — {order.full_name}",
            value=(
                f"📦 {order.package} • 📊 {order.status}\n"
                f"📞 {order.phone}"
            ),
            inline=False,
        )
    return embed


def admin_logs_embed(logs: List[dict]) -> discord.Embed:
    if not logs:
        return discord.Embed(
            title="📜 Admin Logs", description="Δεν υπάρχουν καταχωρήσεις.", color=colors.NEUTRAL
        )
    embed = discord.Embed(title="📜 Πρόσφατες Ενέργειες Διαχειριστών", color=colors.NEUTRAL)
    lines = [
        f"`{log['created_at']}` **{log['actor_name']}** — {log['action']}"
        + (f" _{log['details']}_" if log["details"] else "")
        for log in logs
    ]
    embed.description = "\n".join(lines)[:4000]
    return embed


def inventory_embed(panels: list) -> discord.Embed:
    if not panels:
        return discord.Embed(
            title="📦 Απόθεμα", description="Δεν υπάρχουν καταχωρημένα πακέτα.", color=colors.NEUTRAL
        )
    embed = discord.Embed(title="📦 Διαχείριση Αποθέματος", color=colors.GOLD)
    for panel in panels:
        stock_emoji = "🟢" if panel.stock > 10 else ("🟡" if panel.stock > 0 else "🔴")
        embed.add_field(
            name=f"{stock_emoji} {panel.package_name}",
            value=f"Stock: **{panel.stock}** • Τιμή: **{panel.price:.2f}€**",
            inline=True,
        )
    return embed
