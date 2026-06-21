"""Repository for admin action logs and ticket transcripts."""
from __future__ import annotations

from typing import List, Optional

from database.connection import Database


class AdminLogsRepository:
    def __init__(self, db: Database):
        self.db = db

    async def log(self, actor_id: int, actor_name: str, action: str, details: str = "") -> None:
        await self.db.execute(
            """
            INSERT INTO admin_logs (actor_id, actor_name, action, details)
            VALUES (?, ?, ?, ?)
            """,
            (actor_id, actor_name, action, details),
        )

    async def recent(self, limit: int = 25) -> List[dict]:
        rows = await self.db.fetchall(
            "SELECT * FROM admin_logs ORDER BY created_at DESC LIMIT ?", (limit,)
        )
        return [dict(r) for r in rows]

    async def for_actor(self, actor_id: int, limit: int = 25) -> List[dict]:
        rows = await self.db.fetchall(
            "SELECT * FROM admin_logs WHERE actor_id = ? ORDER BY created_at DESC LIMIT ?",
            (actor_id, limit),
        )
        return [dict(r) for r in rows]


class TranscriptsRepository:
    def __init__(self, db: Database):
        self.db = db

    async def save(self, channel_id: int, content: str, order_number: Optional[int] = None) -> None:
        await self.db.execute(
            """
            INSERT INTO ticket_transcripts (channel_id, order_number, content)
            VALUES (?, ?, ?)
            """,
            (channel_id, order_number, content),
        )

    async def get_for_channel(self, channel_id: int) -> Optional[str]:
        row = await self.db.fetchone(
            """
            SELECT content FROM ticket_transcripts
            WHERE channel_id = ? ORDER BY created_at DESC LIMIT 1
            """,
            (channel_id,),
        )
        return row["content"] if row else None
