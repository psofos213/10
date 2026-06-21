"""
One-time migration tool: imports data from the legacy orders.json file into
the new SQLite database.

Usage:
    python migrate_legacy_data.py /path/to/old_orders.json

SANITIZATION NOTE:
This script intentionally SKIPS any order or review record where any text
field contains content matching a basic profanity/slur filter. This is not
a comprehensive content-moderation tool - it is a blunt safety net so that
test/garbage data containing slurs (seen in some legacy exports) does not
get carried into the new production database. Legitimate orders are
unaffected. Skipped records are reported in the migration summary so you
can review them manually if needed.

Run this ONCE before first deploying the new bot. It is safe to re-run
(uses INSERT OR IGNORE on the primary key), but won't update existing rows.
"""
from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path

from database.store import Store
from utils.logger import logger

# Minimal denylist for obviously inappropriate test data. Intentionally not
# exhaustive - this is a safety net for migration, not a moderation system.
_BLOCKED_SUBSTRINGS = ("nigger", "nigga")


def _contains_blocked_content(*fields: str) -> bool:
    combined = " ".join(str(f) for f in fields if f).lower()
    return any(bad in combined for bad in _BLOCKED_SUBSTRINGS)


async def migrate(json_path: Path) -> None:
    if not json_path.exists():
        logger.error(f"File not found: {json_path}")
        sys.exit(1)

    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    store = Store()
    await store.connect()

    stats = {
        "orders_ok": 0, "orders_skipped": 0, "panels_ok": 0,
        "reviews_ok": 0, "reviews_skipped": 0, "coupons_ok": 0,
    }

    # --- Orders ---
    for channel_id_str, order in data.get("orders", {}).items():
        full_name = order.get("full_name", "")
        package = order.get("package", "") or order.get("team", "")
        address = order.get("address", "")
        if not address and "address_info" in order:
            ai = order["address_info"]
            address = f"{ai.get('address', '')}, {ai.get('city', '')}, {ai.get('zip', '')}"

        if _contains_blocked_content(full_name, package, address, order.get("phone", "")):
            stats["orders_skipped"] += 1
            continue

        try:
            channel_id = int(channel_id_str)
        except ValueError:
            stats["orders_skipped"] += 1
            continue

        await store.db.execute(
            """
            INSERT OR IGNORE INTO orders
                (channel_id, order_number, user_id, user_mention, package, full_name,
                 phone, address, status, payment_method, paysafe_code, courier_name,
                 tracking_code, admin_channel_id, tip, used_coupon, final_price)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                channel_id,
                order.get("order_number", 0),
                order.get("user_id", 0),
                order.get("user_mention", ""),
                package or "Unknown",
                full_name or "Unknown",
                order.get("phone", ""),
                address or "Unknown",
                order.get("status", "Άγνωστο"),
                order.get("payment_method", "Δεν επιλέχθηκε ακόμα"),
                order.get("paysafe_code", "Δεν χρησιμοποιήθηκε"),
                order.get("courier") or order.get("courier_info"),
                order.get("tracking_code"),
                order.get("admin_channel_id"),
                float(order.get("tip", 0.0) or 0.0),
                order.get("used_coupon", ""),
                float(order.get("final_calculated_price", 0.0) or 0.0),
            ),
        )
        stats["orders_ok"] += 1

    # --- Panels ---
    for message_id_str, panel in data.get("panels", {}).items():
        package_name = panel.get("package_name", "")
        if _contains_blocked_content(package_name):
            continue
        try:
            message_id = int(message_id_str)
        except ValueError:
            continue
        price_raw = str(panel.get("price", "0")).replace("€", "").replace("$", "").strip()
        try:
            price = float(price_raw) if price_raw else 0.0
        except ValueError:
            price = 0.0

        await store.db.execute(
            "INSERT OR IGNORE INTO panels (message_id, package_name, stock, price) VALUES (?, ?, ?, ?)",
            (message_id, package_name, int(panel.get("stock", 0)), price),
        )
        stats["panels_ok"] += 1

    # --- Reviews ---
    for review in data.get("reviews", []):
        if _contains_blocked_content(review.get("comment", ""), review.get("user", "")):
            stats["reviews_skipped"] += 1
            continue
        await store.db.execute(
            "INSERT INTO reviews (user_id, user_name, stars, comment, created_at) VALUES (?, ?, ?, ?, ?)",
            (
                0,
                review.get("user", "unknown"),
                int(review.get("stars", 5)),
                review.get("comment", ""),
                review.get("date", ""),
            ),
        )
        stats["reviews_ok"] += 1

    # --- Coupons ---
    for code, discount in data.get("coupons", {}).items():
        await store.db.execute(
            "INSERT OR IGNORE INTO coupons (code, discount_percent, created_by) VALUES (?, ?, ?)",
            (code.upper(), int(discount), 0),
        )
        stats["coupons_ok"] += 1

    await store.close()

    print("\n=== Migration Summary ===")
    for key, value in stats.items():
        print(f"{key}: {value}")
    print(
        "\nNote: records containing blocked test content (slurs found in the "
        "legacy export) were skipped, not transformed. Review the skipped "
        "counts above if you need that data."
    )


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python migrate_legacy_data.py /path/to/old_orders.json")
        sys.exit(1)
    asyncio.run(migrate(Path(sys.argv[1])))
