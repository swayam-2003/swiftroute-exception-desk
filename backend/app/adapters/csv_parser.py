import csv
import io
from datetime import datetime

from app.domain.entities import Delivery, DeliveryStatus


def parse_deliveries_csv(content: str | bytes) -> list[Delivery]:
    if isinstance(content, bytes):
        content = content.decode("utf-8")
    reader = csv.DictReader(io.StringIO(content))
    deliveries: list[Delivery] = []
    for row in reader:
        deliveries.append(
            Delivery(
                id=row["id"],
                order_ref=row["order_ref"],
                city=row["city"],
                status=DeliveryStatus(row["status"]),
                hub_id=row["hub_id"],
                promised_by=datetime.fromisoformat(row["promised_by"]),
                created_at=datetime.fromisoformat(row["created_at"]),
                last_hub_scan_at=_opt(row.get("last_hub_scan_at")),
                customer_contacted_at=_opt(row.get("customer_contacted_at")),
                last_ops_reply_at=_opt(row.get("last_ops_reply_at")),
                customer_name=row.get("customer_name", "") or "",
                tracking_note=row.get("tracking_note", "") or "",
            )
        )
    return deliveries


def _opt(value: str | None) -> datetime | None:
    if not value or not value.strip():
        return None
    return datetime.fromisoformat(value)