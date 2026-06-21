"""Repository for stock panel (product listing) queries."""
from __future__ import annotations

from typing import List, Optional

from database.connection import Database
from database.models import Panel


class PanelsRepository:
    def __init__(self, db: Database):
        self.db = db

    async def save(self, message_id: int, package_name: str, stock: int, price: float) -> None:
        await self.db.execute(
            """
            INSERT INTO panels (message_id, package_name, stock, price)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(message_id) DO UPDATE SET
                package_name = excluded.package_name,
                stock = excluded.stock,
                price = excluded.price
            """,
            (message_id, package_name, stock, price),
        )

    async def get(self, message_id: int) -> Optional[Panel]:
        row = await self.db.fetchone("SELECT * FROM panels WHERE message_id = ?", (message_id,))
        return Panel.from_row(row) if row else None

    async def get_by_package(self, package_name: str) -> Optional[Panel]:
        row = await self.db.fetchone(
            "SELECT * FROM panels WHERE package_name = ? ORDER BY created_at DESC LIMIT 1",
            (package_name,),
        )
        return Panel.from_row(row) if row else None

    async def all(self) -> List[Panel]:
        rows = await self.db.fetchall("SELECT * FROM panels ORDER BY created_at DESC")
        return [Panel.from_row(r) for r in rows]

    async def search_names(self, query: str, limit: int = 25) -> List[Panel]:
        rows = await self.db.fetchall(
            "SELECT * FROM panels WHERE package_name LIKE ? LIMIT ?",
            (f"%{query}%", limit),
        )
        return [Panel.from_row(r) for r in rows]

    async def set_stock(self, package_name: str, new_stock: int) -> bool:
        cursor = await self.db.execute(
            "UPDATE panels SET stock = ? WHERE package_name = ?",
            (new_stock, package_name),
        )
        return cursor.rowcount > 0

    async def decrease_stock_for_package(self, package_name: str, amount: int = 1) -> bool:
        """Decrease stock only for the panel matching the ordered package.

        Note: this fixes a bug in the original bot, which decremented stock on
        EVERY panel whenever any order shipped. Only the relevant package's
        stock is now decremented.
        """
        cursor = await self.db.execute(
            "UPDATE panels SET stock = MAX(stock - ?, 0) WHERE package_name = ?",
            (amount, package_name),
        )
        return cursor.rowcount > 0

    async def delete_by_package(self, package_name: str) -> bool:
        cursor = await self.db.execute(
            "DELETE FROM panels WHERE package_name = ?", (package_name,)
        )
        return cursor.rowcount > 0

    async def total_stock(self) -> int:
        row = await self.db.fetchone("SELECT COALESCE(SUM(stock), 0) AS total FROM panels")
        return row["total"]
