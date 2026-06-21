"""Repository for customer reviews."""
from __future__ import annotations

from typing import List, Optional

from database.connection import Database
from database.models import Review


class ReviewsRepository:
    def __init__(self, db: Database):
        self.db = db

    async def create(
        self, user_id: int, user_name: str, stars: int, comment: str,
        order_number: Optional[int] = None,
    ) -> None:
        await self.db.execute(
            """
            INSERT INTO reviews (user_id, user_name, stars, comment, order_number)
            VALUES (?, ?, ?, ?, ?)
            """,
            (user_id, user_name, stars, comment, order_number),
        )

    async def all(self) -> List[Review]:
        rows = await self.db.fetchall("SELECT * FROM reviews ORDER BY created_at DESC")
        return [Review.from_row(r) for r in rows]

    async def for_user(self, user_id: int) -> List[Review]:
        rows = await self.db.fetchall(
            "SELECT * FROM reviews WHERE user_id = ? ORDER BY created_at DESC", (user_id,)
        )
        return [Review.from_row(r) for r in rows]

    async def average_rating(self) -> tuple[float, int]:
        row = await self.db.fetchone(
            "SELECT COALESCE(AVG(stars), 0) AS avg_stars, COUNT(*) AS count FROM reviews"
        )
        return row["avg_stars"], row["count"]
