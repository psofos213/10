"""SQLite schema for the StickerShop bot. Applied once on startup via init_db()."""

SCHEMA = """
CREATE TABLE IF NOT EXISTS orders (
    channel_id        INTEGER PRIMARY KEY,
    order_number      INTEGER NOT NULL,
    user_id           INTEGER NOT NULL,
    user_mention      TEXT NOT NULL,
    package           TEXT NOT NULL,
    full_name         TEXT NOT NULL,
    phone             TEXT NOT NULL,
    address           TEXT NOT NULL,
    status            TEXT NOT NULL DEFAULT 'Επιλογή πληρωμής...',
    payment_method    TEXT NOT NULL DEFAULT 'Δεν επιλέχθηκε ακόμα',
    paysafe_code      TEXT NOT NULL DEFAULT 'Δεν χρησιμοποιήθηκε',
    courier_name      TEXT,
    tracking_code     TEXT,
    admin_channel_id  INTEGER,
    tip               REAL NOT NULL DEFAULT 0.0,
    used_coupon       TEXT NOT NULL DEFAULT '',
    final_price       REAL NOT NULL DEFAULT 0.0,
    created_at        TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at        TEXT NOT NULL DEFAULT (datetime('now')),
    shipped_at        TEXT,
    closed_at         TEXT
);

CREATE INDEX IF NOT EXISTS idx_orders_user_id ON orders(user_id);
CREATE INDEX IF NOT EXISTS idx_orders_status ON orders(status);
CREATE INDEX IF NOT EXISTS idx_orders_order_number ON orders(order_number);

CREATE TABLE IF NOT EXISTS panels (
    message_id    INTEGER PRIMARY KEY,
    package_name  TEXT NOT NULL,
    stock         INTEGER NOT NULL DEFAULT 0,
    price         REAL NOT NULL DEFAULT 0.0,
    created_at    TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_panels_package_name ON panels(package_name);

CREATE TABLE IF NOT EXISTS reviews (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id       INTEGER NOT NULL,
    user_name     TEXT NOT NULL,
    order_number  INTEGER,
    stars         INTEGER NOT NULL CHECK (stars BETWEEN 1 AND 5),
    comment       TEXT NOT NULL,
    created_at    TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_reviews_user_id ON reviews(user_id);

CREATE TABLE IF NOT EXISTS coupons (
    code              TEXT PRIMARY KEY,
    discount_percent  INTEGER NOT NULL CHECK (discount_percent BETWEEN 1 AND 100),
    created_by        INTEGER,
    created_at        TEXT NOT NULL DEFAULT (datetime('now')),
    active            INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS admin_logs (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    actor_id    INTEGER NOT NULL,
    actor_name  TEXT NOT NULL,
    action      TEXT NOT NULL,
    details     TEXT,
    created_at  TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_admin_logs_actor ON admin_logs(actor_id);

CREATE TABLE IF NOT EXISTS ticket_transcripts (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    channel_id    INTEGER NOT NULL,
    order_number  INTEGER,
    content       TEXT NOT NULL,
    created_at    TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_transcripts_channel ON ticket_transcripts(channel_id);
"""
