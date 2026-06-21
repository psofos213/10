"""Embed builders for the shop panel, FAQ, and order flow."""
from __future__ import annotations

import discord

from database.models import Order
from embeds import colors


def shop_panel_embed() -> discord.Embed:
    embed = discord.Embed(
        title="🎨 StickerShop — Επίσημο Κατάστημα",
        description=(
            "Καλωσήρθατε στο κατάστημά μας! Επιλέξτε μια ενέργεια από το μενού "
            "παρακάτω για να ξεκινήσετε.\n\n"
            "🛒 **Αγορά Stickers** — Ξεκινήστε μια νέα παραγγελία\n"
            "❓ **Βοήθεια / FAQ** — Συχνές ερωτήσεις"
        ),
        color=colors.PRIMARY,
    )
    embed.set_footer(text="StickerShop • Γρήγορη & Ασφαλής Εξυπηρέτηση")
    return embed


def faq_embed() -> discord.Embed:
    embed = discord.Embed(
        title="❓ Βοήθεια & Συχνές Ερωτήσεις",
        color=colors.INFO,
        description=(
            "**Πώς πληρώνω;**\n"
            "Δεχόμαστε PayPal, PaySafe και Τραπεζική Μεταφορά.\n\n"
            "**Πόσο χρόνο κάνει η αποστολή;**\n"
            "Συνήθως 1-3 εργάσιμες ημέρες με Box Now ή ACS.\n\n"
            "**Είναι ασφαλή τα στοιχεία μου;**\n"
            "Ναι — μόνο η ομάδα διαχείρισης βλέπει τα στοιχεία αποστολής, και "
            "το κανάλι παραγγελίας διαγράφεται μετά την ολοκλήρωση.\n\n"
            "Χρειάζεστε κάτι άλλο; Ανοίξτε ένα ticket και ρωτήστε μας!"
        ),
    )
    return embed


def payment_method_embed() -> discord.Embed:
    return discord.Embed(
        title="💳 Επιλογή Τρόπου Πληρωμής",
        description="Επιλέξτε πώς θέλετε να πληρώσετε πατώντας ένα από τα κουμπιά:",
        color=colors.PRIMARY,
    )


def order_submitted_embed(method: str) -> discord.Embed:
    return discord.Embed(
        title="✅ Τα στοιχεία στάλθηκαν!",
        description=(
            f"Τρόπος πληρωμής: **{method}**\n"
            f"Η παραγγελία σας εξετάζεται από την ομάδα μας."
        ),
        color=colors.SUCCESS,
    )


def admin_order_embed(order: Order, discount: int, final_price: float) -> discord.Embed:
    discount_text = "Καμία" if discount <= 0 else f"**{discount}%**"
    embed = discord.Embed(
        title=f"📋 Παραγγελία #{order.order_number}",
        color=colors.WARNING,
        description=(
            f"**Πελάτης:** {order.user_mention}\n\n"
            f"📦 **Πακέτο:** {order.package}\n"
            f"👤 **Όνομα:** {order.full_name}\n"
            f"📞 **Τηλέφωνο:** {order.phone}\n"
            f"📍 **Διεύθυνση:** {order.address}\n\n"
            f"💳 **Τρόπος Πληρωμής:** {order.payment_method}\n"
            f"🏷️ **Κουπόνι:** `{order.used_coupon or 'Κανένα'}`\n"
            f"📉 **Έκπτωση:** {discount_text}\n"
            f"💰 **Τελικό Ποσό:** **{final_price:.2f}€**"
        ),
    )
    if order.payment_method == "PaySafe":
        embed.add_field(name="🔑 Κωδικός PaySafe", value=f"`{order.paysafe_code}`", inline=False)
    embed.add_field(name="📊 Κατάσταση", value="⏳ **Εκκρεμεί έλεγχος πληρωμής**", inline=False)
    return embed


def payment_confirmed_embed() -> discord.Embed:
    embed = discord.Embed(color=colors.GOLD)
    embed.add_field(
        name="📊 Κατάσταση",
        value="✅ **Η πληρωμή εγκρίθηκε! Το πακέτο ετοιμάζεται.**",
        inline=False,
    )
    return embed


def tip_prompt_embed() -> discord.Embed:
    return discord.Embed(
        title="🎁 Στήριξε το Project (Προαιρετικό)",
        description=(
            "Η πληρωμή σου επιβεβαιώθηκε και το πακέτο σου ετοιμάζεται!\n\n"
            "Αν θες να αφήσεις ένα μικρό φιλοδώρημα, πάτησε το κουμπί παρακάτω. "
            "Αν όχι, απλά παρέκαμψε."
        ),
        color=colors.PURPLE,
    )


def shipped_feedback_embed(courier_name: str, tracking_code: str) -> discord.Embed:
    return discord.Embed(
        title="🎉 Η παραγγελία σας ολοκληρώθηκε!",
        description=(
            f"Το δέμα σας απεστάλη με **{courier_name}**, κωδικός: `{tracking_code}`.\n\n"
            f"**Θέλουμε τη γνώμη σας!** Βαθμολογήστε μας πριν κλείσει το κανάλι."
        ),
        color=colors.PURPLE,
    )


def order_canceled_embed() -> discord.Embed:
    return discord.Embed(
        title="❌ Η Παραγγελία Ακυρώθηκε",
        description="Το κανάλι θα διαγραφεί σύντομα.",
        color=colors.DANGER,
    )
