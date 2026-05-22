"""
SQLite database for Dar Al-Mashaleh client archive.
Offline, file-based, no external services.

Tables:
  - clients       : core client record (name, phone)
  - orders        : one row per order, linked to a client
                    fields: fabric type, pattern, model no., installation,
                    kohl (تكحيل), notes
  - measurements  : 1-to-1 with an order, holding all body measurements
"""

from __future__ import annotations

import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator


# Database lives next to the executable / project root for portability.
DB_DIR = Path(os.environ.get("DAR_DATA_DIR", Path(__file__).resolve().parent.parent / "data"))
DB_PATH = DB_DIR / "archive.db"


SCHEMA = """
CREATE TABLE IF NOT EXISTS clients (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT    NOT NULL,
    phone       TEXT    NOT NULL,
    created_at  TEXT    NOT NULL DEFAULT (datetime('now','localtime'))
);

CREATE INDEX IF NOT EXISTS idx_clients_name  ON clients(name);
CREATE INDEX IF NOT EXISTS idx_clients_phone ON clients(phone);

CREATE TABLE IF NOT EXISTS orders (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    client_id     INTEGER NOT NULL,
    fabric_type   TEXT,   -- نوع القماش
    pattern       TEXT,   -- النقشة
    model_no      TEXT,   -- رقم الموديل
    installation  TEXT,   -- التركيب
    kohl          TEXT,   -- التكحيل
    notes         TEXT,   -- الملاحظات
    created_at    TEXT    NOT NULL DEFAULT (datetime('now','localtime')),
    FOREIGN KEY (client_id) REFERENCES clients(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_orders_client ON orders(client_id);

CREATE TABLE IF NOT EXISTS measurements (
    order_id     INTEGER PRIMARY KEY,
    hand         TEXT,  -- مقاس اليد
    matn         TEXT,  -- مقاس المتن
    hufra        TEXT,  -- مقاس الحفرة
    zari_length  TEXT,  -- طول الزري
    zari_width   TEXT,  -- عرض الزري
    front_pleat  TEXT,  -- خبانة أمام
    back_pleat   TEXT,  -- خبانة خلف
    perimeter    TEXT,  -- المحيط
    front_length TEXT,  -- الطول أمام
    back_length  TEXT,  -- الطول خلف
    chest        TEXT,  -- الصدر
    belly        TEXT,  -- البطن
    waist        TEXT,  -- الخصر
    shoulder     TEXT,  -- الكتف
    length       TEXT,  -- الطول
    FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE
);
"""


def init_db() -> None:
    """Create the data directory and apply the schema if needed."""
    DB_DIR.mkdir(parents=True, exist_ok=True)
    with connect() as conn:
        conn.executescript(SCHEMA)


@contextmanager
def connect() -> Iterator[sqlite3.Connection]:
    """Yield a SQLite connection with foreign keys ON and row factory set."""
    DB_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    try:
        conn.execute("PRAGMA foreign_keys = ON;")
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
