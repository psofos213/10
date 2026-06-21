"""Typed dataclasses mirroring the SQLite schema. Keeps query results type-safe
instead of passing raw dicts/tuples around the codebase."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass
class Order:
    channel_id: int
    order_number: int
    user_id: int
    user_mention: str
    package: str
    full_name: str
    phone: str
    address: str
    status: str = "Επιλογή πληρωμής..."
    payment_method: str = "Δεν επιλέχθηκε ακόμα"
    paysafe_code: str = "Δεν χρησιμοποιήθηκε"
    courier_name: Optional[str] = None
    tracking_code: Optional[str] = None
    admin_channel_id: Optional[int] = None
    tip: float = 0.0
    used_coupon: str = ""
    final_price: float = 0.0
    created_at: Optional[str] = None
    updated_at: Optional[str] = None
    shipped_at: Optional[str] = None
    closed_at: Optional[str] = None

    @classmethod
    def from_row(cls, row) -> "Order":
        return cls(**dict(row))


@dataclass
class Panel:
    message_id: int
    package_name: str
    stock: int = 0
    price: float = 0.0
    created_at: Optional[str] = None

    @classmethod
    def from_row(cls, row) -> "Panel":
        return cls(**dict(row))


@dataclass
class Review:
    user_id: int
    user_name: str
    stars: int
    comment: str
    id: Optional[int] = None
    order_number: Optional[int] = None
    created_at: Optional[str] = None

    @classmethod
    def from_row(cls, row) -> "Review":
        return cls(**dict(row))


@dataclass
class Coupon:
    code: str
    discount_percent: int
    created_by: Optional[int] = None
    created_at: Optional[str] = None
    active: bool = True

    @classmethod
    def from_row(cls, row) -> "Coupon":
        d = dict(row)
        d["active"] = bool(d["active"])
        return cls(**d)
