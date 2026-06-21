"""
Unified data-access facade.

Instantiated once at bot startup as `bot.store`, giving every cog/view/modal
a single consistent entry point: `bot.store.orders`, `bot.store.panels`, etc.
"""
from __future__ import annotations

from database.admin_repo import AdminLogsRepository, TranscriptsRepository
from database.connection import Database
from database.coupons_repo import CouponsRepository
from database.orders_repo import OrdersRepository
from database.panels_repo import PanelsRepository
from database.reviews_repo import ReviewsRepository


class Store:
    def __init__(self):
        self.db = Database()
        self.orders = OrdersRepository(self.db)
        self.panels = PanelsRepository(self.db)
        self.reviews = ReviewsRepository(self.db)
        self.coupons = CouponsRepository(self.db)
        self.admin_logs = AdminLogsRepository(self.db)
        self.transcripts = TranscriptsRepository(self.db)

    async def connect(self) -> None:
        await self.db.connect()

    async def close(self) -> None:
        await self.db.close()
