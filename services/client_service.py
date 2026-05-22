"""
Business logic for clients, orders, and measurements.
All persistence goes through this layer; the UI must not touch SQL directly.
"""

from __future__ import annotations

from typing import List, Optional

from models.database import connect
from models.entities import Client, Order, Measurements, MEASUREMENT_LABELS


# ---------------------------------------------------------------------------
# Clients
# ---------------------------------------------------------------------------
def create_client(name: str, phone: str) -> int:
    name = (name or "").strip()
    phone = (phone or "").strip()
    if not name:
        raise ValueError("اسم العميل مطلوب")
    if not phone:
        raise ValueError("رقم الموبايل مطلوب")
    with connect() as conn:
        cur = conn.execute(
            "INSERT INTO clients (name, phone) VALUES (?, ?)", (name, phone)
        )
        return int(cur.lastrowid)


def update_client(client_id: int, name: str, phone: str) -> None:
    with connect() as conn:
        conn.execute(
            "UPDATE clients SET name=?, phone=? WHERE id=?",
            (name.strip(), phone.strip(), client_id),
        )


def delete_client(client_id: int) -> None:
    with connect() as conn:
        conn.execute("DELETE FROM clients WHERE id=?", (client_id,))


def get_client(client_id: int) -> Optional[Client]:
    with connect() as conn:
        row = conn.execute("SELECT * FROM clients WHERE id=?", (client_id,)).fetchone()
        return _row_to_client(row) if row else None


def list_clients(query: str = "") -> List[Client]:
    """List all clients, or filter by name/phone substring (case-insensitive)."""
    q = (query or "").strip()
    with connect() as conn:
        if q:
            like = f"%{q}%"
            rows = conn.execute(
                "SELECT * FROM clients "
                "WHERE name LIKE ? OR phone LIKE ? "
                "ORDER BY name COLLATE NOCASE",
                (like, like),
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT * FROM clients ORDER BY name COLLATE NOCASE"
            ).fetchall()
        return [_row_to_client(r) for r in rows]


def count_orders(client_id: int) -> int:
    with connect() as conn:
        row = conn.execute(
            "SELECT COUNT(*) AS c FROM orders WHERE client_id=?", (client_id,)
        ).fetchone()
        return int(row["c"])


# ---------------------------------------------------------------------------
# Orders + Measurements
# ---------------------------------------------------------------------------
def create_order(order: Order) -> int:
    if not order.client_id:
        raise ValueError("client_id مطلوب لإنشاء طلب")
    with connect() as conn:
        cur = conn.execute(
            """
            INSERT INTO orders
                (client_id, fabric_type, pattern, model_no, installation, kohl, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                order.client_id,
                order.fabric_type,
                order.pattern,
                order.model_no,
                order.installation,
                order.kohl,
                order.notes,
            ),
        )
        order_id = int(cur.lastrowid)
        _upsert_measurements(conn, order_id, order.measurements)
        return order_id


def update_order(order: Order) -> None:
    if not order.id:
        raise ValueError("order.id مطلوب للتحديث")
    with connect() as conn:
        conn.execute(
            """
            UPDATE orders SET
                fabric_type=?, pattern=?, model_no=?,
                installation=?, kohl=?, notes=?
            WHERE id=?
            """,
            (
                order.fabric_type,
                order.pattern,
                order.model_no,
                order.installation,
                order.kohl,
                order.notes,
                order.id,
            ),
        )
        _upsert_measurements(conn, order.id, order.measurements)


def delete_order(order_id: int) -> None:
    with connect() as conn:
        conn.execute("DELETE FROM orders WHERE id=?", (order_id,))


def list_orders(client_id: int) -> List[Order]:
    with connect() as conn:
        rows = conn.execute(
            """
            SELECT o.*,
                   m.hand, m.matn, m.hufra, m.zari_length, m.zari_width,
                   m.front_pleat, m.back_pleat, m.perimeter,
                   m.front_length, m.back_length,
                   m.chest, m.belly, m.waist, m.shoulder, m.length
            FROM orders o
            LEFT JOIN measurements m ON m.order_id = o.id
            WHERE o.client_id = ?
            ORDER BY o.id DESC
            """,
            (client_id,),
        ).fetchall()
        return [_row_to_order(r) for r in rows]


def get_order(order_id: int) -> Optional[Order]:
    with connect() as conn:
        row = conn.execute(
            """
            SELECT o.*,
                   m.hand, m.matn, m.hufra, m.zari_length, m.zari_width,
                   m.front_pleat, m.back_pleat, m.perimeter,
                   m.front_length, m.back_length,
                   m.chest, m.belly, m.waist, m.shoulder, m.length
            FROM orders o
            LEFT JOIN measurements m ON m.order_id = o.id
            WHERE o.id = ?
            """,
            (order_id,),
        ).fetchone()
        return _row_to_order(row) if row else None


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------
def _upsert_measurements(conn, order_id: int, m: Measurements) -> None:
    fields = list(MEASUREMENT_LABELS.keys())  # canonical order
    placeholders = ",".join(["?"] * (len(fields) + 1))
    cols = ",".join(["order_id"] + fields)
    updates = ",".join([f"{f}=excluded.{f}" for f in fields])
    values = [order_id] + [getattr(m, f, "") or "" for f in fields]
    conn.execute(
        f"INSERT INTO measurements ({cols}) VALUES ({placeholders}) "
        f"ON CONFLICT(order_id) DO UPDATE SET {updates}",
        values,
    )


def _row_to_client(row) -> Client:
    return Client(
        id=row["id"],
        name=row["name"],
        phone=row["phone"],
        created_at=row["created_at"],
    )


def _row_to_order(row) -> Order:
    m = Measurements(
        order_id=row["id"],
        hand=row["hand"] or "",
        matn=row["matn"] or "",
        hufra=row["hufra"] or "",
        zari_length=row["zari_length"] or "",
        zari_width=row["zari_width"] or "",
        front_pleat=row["front_pleat"] or "",
        back_pleat=row["back_pleat"] or "",
        perimeter=row["perimeter"] or "",
        front_length=row["front_length"] or "",
        back_length=row["back_length"] or "",
        chest=row["chest"] or "",
        belly=row["belly"] or "",
        waist=row["waist"] or "",
        shoulder=row["shoulder"] or "",
        length=row["length"] or "",
    )
    return Order(
        id=row["id"],
        client_id=row["client_id"],
        fabric_type=row["fabric_type"] or "",
        pattern=row["pattern"] or "",
        model_no=row["model_no"] or "",
        installation=row["installation"] or "",
        kohl=row["kohl"] or "",
        notes=row["notes"] or "",
        created_at=row["created_at"],
        measurements=m,
    )
