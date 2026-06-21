"""Repository for order CRUD and order-derived statistics."""
from __future__ import annotations

import random
from typing import List, Optional

from database.connection import Database
from database.models import Order


class OrdersRepository:
    def __init__(self, db: Database):
        self.db = db

    async def create(
        self,
        channel_id: int,
        user_id: int,
        user_mention: str,
        package: str,
        full_name: str,
        phone: str,
        address: str,
    ) -> Order:
        order_number = random.randint(1000, 9999)
        await self.db.execute(
            """
            INSERT INTO orders
                (channel_id, order_number, user_id, user_mention, package,
                 full_name, phone, address)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (channel_id, order_number, user_id, user_mention, package, full_name, phone, address),
        )
        return await self.get(channel_id)

    async def get(self, channel_id: int) -> Optional[Order]:
        row = await self.db.fetchone("SELECT * FROM orders WHERE channel_id = ?", (channel_id,))
        return Order.from_row(row) if row else None

    async def get_by_order_number(self, order_number: int) -> Optional[Order]:
        row = await self.db.fetchone(
            "SELECT * FROM orders WHERE order_number = ?", (order_number,)
        )
        return Order.from_row(row) if row else None

    async def update_field(self, channel_id: int, field: str, value) -> None:
        # field is always passed from trusted internal call sites (never raw user
        # input), validated against an allowlist below before being interpolated.
        allowed_fields = {
            "status", "payment_method", "paysafe_code", "courier_name",
            "tracking_code", "admin_channel_id", "tip", "used_coupon",
            "final_price", "shipped_at", "closed_at", "package", "full_name",
            "phone", "address",
        }
        if field not in allowed_fields:
            raise ValueError(f"Refusing to update unrecognized order field: {field}")

        await self.db.execute(
            f"UPDATE orders SET {field} = ?, updated_at = datetime('now') WHERE channel_id = ?",
            (value, channel_id),
        )

    async def search_by_user(self, user_id: int) -> List[Order]:
        rows = await self.db.fetchall(
            "SELECT * FROM orders WHERE user_id = ? ORDER BY created_at DESC", (user_id,)
        )
        return [Order.from_row(r) for r in rows]

    async def search(
        self,
        query: Optional[str] = None,
        status: Optional[str] = None,
        limit: int = 25,
    ) -> List[Order]:
        """Search orders by order number, customer name, phone, or package."""
        sql = "SELECT * FROM orders WHERE 1=1"
        params: list = []

        if query:
            sql += (
                " AND (CAST(order_number AS TEXT) LIKE ? OR full_name LIKE ? "
                "OR phone LIKE ? OR package LIKE ?)"
            )
            like = f"%{query}%"
            params.extend([like, like, like, like])

        if status:
            sql += " AND status = ?"
            params.append(status)

        sql += " ORDER BY created_at DESC LIMIT ?"
        params.append(limit)

        rows = await self.db.fetchall(sql, tuple(params))
        return [Order.from_row(r) for r in rows]

    async def all(self) -> List[Order]:
        rows = await self.db.fetchall("SELECT * FROM orders ORDER BY created_at DESC")
        return [Order.from_row(r) for r in rows]

    async def stats_summary(self) -> dict:
        """Aggregate revenue/order counts in a single query instead of looping in Python."""
        row = await self.db.fetchone(
            """
            SELECT
                COUNT(*) FILTER (WHERE status = 'Απεστάλη') AS completed_orders,
                COUNT(*) FILTER (WHERE status = 'Ακυρώθηκε') AS canceled_orders,
                COUNT(*) AS total_orders,
                COALESCE(SUM(final_price) FILTER (WHERE status = 'Απεστάλη'), 0) AS product_revenue,
                COALESCE(SUM(tip) FILTER (WHERE status = 'Απεστάλη'), 0) AS tip_revenue
            FROM orders
            """
        )
        d = dict(row)
        d["total_revenue"] = d["product_revenue"] + d["tip_revenue"]
        return d

    async def period_report(self, days: int) -> dict:
        """Revenue/order stats for the last N days - powers daily/weekly/monthly reports."""
        row = await self.db.fetchone(
            f"""
            SELECT
                COUNT(*) AS orders_count,
                COALESCE(SUM(final_price), 0) AS product_revenue,
                COALESCE(SUM(tip), 0) AS tip_revenue
            FROM orders
            WHERE status = 'Απεστάλη'
              AND shipped_at >= datetime('now', '-{int(days)} days')
            """
        )
        d = dict(row)
        d["total_revenue"] = d["product_revenue"] + d["tip_revenue"]
        return d
