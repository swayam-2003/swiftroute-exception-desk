import sqlite3
from datetime import datetime
from pathlib import Path

from app.domain.entities import Delivery, DeliveryStatus
from app.ports.repositories import IDeliveryRepository

SCHEMA = """
CREATE TABLE IF NOT EXISTS deliveries (
    id TEXT PRIMARY KEY,
    order_ref TEXT NOT NULL,
    city TEXT NOT NULL,
    status TEXT NOT NULL,
    hub_id TEXT NOT NULL,
    promised_by TEXT NOT NULL,
    created_at TEXT NOT NULL,
    last_hub_scan_at TEXT,
    customer_contacted_at TEXT,
    last_ops_reply_at TEXT,
    customer_name TEXT DEFAULT '',
    tracking_note TEXT DEFAULT ''
);
"""


def _parse_dt(value: str | None) -> datetime | None:
    if not value:
        return None
    return datetime.fromisoformat(value)


def _fmt_dt(value: datetime | None) -> str | None:
    if value is None:
        return None
    return value.isoformat()


def delivery_from_row(row: sqlite3.Row) -> Delivery:
    return Delivery(
        id=row["id"],
        order_ref=row["order_ref"],
        city=row["city"],
        status=DeliveryStatus(row["status"]),
        hub_id=row["hub_id"],
        promised_by=datetime.fromisoformat(row["promised_by"]),
        created_at=datetime.fromisoformat(row["created_at"]),
        last_hub_scan_at=_parse_dt(row["last_hub_scan_at"]),
        customer_contacted_at=_parse_dt(row["customer_contacted_at"]),
        last_ops_reply_at=_parse_dt(row["last_ops_reply_at"]),
        customer_name=row["customer_name"] or "",
        tracking_note=row["tracking_note"] or "",
    )


class SqliteDeliveryRepository(IDeliveryRepository):
    def __init__(self, db_path: Path):
        self._path = db_path
        self._conn = sqlite3.connect(db_path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._conn.execute(SCHEMA)
        self._conn.commit()

    def list_all(self) -> list[Delivery]:
        cur = self._conn.execute("SELECT * FROM deliveries")
        return [delivery_from_row(r) for r in cur.fetchall()]

    def get_by_id(self, delivery_id: str) -> Delivery | None:
        cur = self._conn.execute("SELECT * FROM deliveries WHERE id = ?", (delivery_id,))
        row = cur.fetchone()
        return delivery_from_row(row) if row else None

    def replace_all(self, deliveries: list[Delivery]) -> None:
        self._conn.execute("DELETE FROM deliveries")
        self._conn.executemany(
            """
            INSERT INTO deliveries (
                id, order_ref, city, status, hub_id, promised_by, created_at,
                last_hub_scan_at, customer_contacted_at, last_ops_reply_at,
                customer_name, tracking_note
            ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)
            """,
            [
                (
                    d.id,
                    d.order_ref,
                    d.city,
                    d.status.value,
                    d.hub_id,
                    _fmt_dt(d.promised_by),
                    _fmt_dt(d.created_at),
                    _fmt_dt(d.last_hub_scan_at),
                    _fmt_dt(d.customer_contacted_at),
                    _fmt_dt(d.last_ops_reply_at),
                    d.customer_name,
                    d.tracking_note,
                )
                for d in deliveries
            ],
        )
        self._conn.commit()