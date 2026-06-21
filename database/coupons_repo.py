"""Repository for discount coupons."""
from __future__ import annotations

from typing import List, Optional

from database.connection import Database
from database.models import Coupon


class CouponsRepository:
    def __init__(self, db: Database):
        self.db = db

    async def create(self, code: str, discount_percent: int, created_by: int) -> None:
        await self.db.execute(
            """
            INSERT INTO coupons (code, discount_percent, created_by)
            VALUES (?, ?, ?)
            """,
            (code.upper().strip(), discount_percent, created_by),
        )

    async def get(self, code: str) -> Optional[Coupon]:
        if not code:
            return None
        row = await self.db.fetchone(
            "SELECT * FROM coupons WHERE code = ? AND active = 1", (code.upper().strip(),)
        )
        return Coupon.from_row(row) if row else None

    async def get_discount(self, code: str) -> int:
        coupon = await self.get(code)
        return coupon.discount_percent if coupon else 0

    async def exists(self, code: str) -> bool:
        row = await self.db.fetchone(
            "SELECT 1 FROM coupons WHERE code = ?", (code.upper().strip(),)
        )
        return row is not None

    async def deactivate(self, code: str) -> bool:
        cursor = await self.db.execute(
            "UPDATE coupons SET active = 0 WHERE code = ?", (code.upper().strip(),)
        )
        return cursor.rowcount > 0

    async def all_active(self) -> List[Coupon]:
        rows = await self.db.fetchall("SELECT * FROM coupons WHERE active = 1")
        return [Coupon.from_row(r) for r in rows]
