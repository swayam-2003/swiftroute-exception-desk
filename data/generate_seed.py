#!/usr/bin/env python3
"""Generate fictional SwiftRoute delivery data (CSV + optional SQLite load)."""

import csv
import random
import sys
from datetime import datetime, timedelta
from pathlib import Path

CITIES = ["Bridgewater", "Harborford", "Millcrest"]
HUBS = {
    "Bridgewater": "BW-01",
    "Harborford": "HF-02",
    "Millcrest": "MC-03",
}
STATUSES_OPEN = ["created", "at_hub", "in_transit", "out_for_delivery"]

OUTPUT = Path(__file__).resolve().parent / "deliveries.csv"


def main() -> None:
    random.seed(42)
    now = datetime(2026, 11, 30, 10, 0, 0)
    rows: list[dict[str, str]] = []

    for i in range(500):
        city = CITIES[i % 3]
        created = now - timedelta(hours=random.randint(6, 72))
        promised = created + timedelta(hours=random.randint(12, 48))
        status = "delivered" if random.random() < 0.82 else random.choice(STATUSES_OPEN)

        last_hub = created + timedelta(hours=random.randint(2, 20))
        if status == "in_transit" and random.random() < 0.15:
            last_hub = now - timedelta(hours=random.randint(26, 48))
        elif status in ("at_hub", "in_transit", "out_for_delivery"):
            last_hub = now - timedelta(hours=random.randint(1, 8))

        if random.random() < 0.05 and status != "delivered":
            promised = now - timedelta(hours=random.randint(1, 12))

        customer_contacted = ""
        last_ops_reply = ""
        if random.random() < 0.04 and status != "delivered":
            customer_contacted = (now - timedelta(hours=2)).isoformat()
            if random.random() < 0.4:
                last_ops_reply = (now - timedelta(hours=1)).isoformat()

        at_risk = (
            status in ("in_transit", "at_hub")
            and timedelta(0) < (promised - now) <= timedelta(hours=2)
            and random.random() < 0.3
        )
        if at_risk:
            promised = now + timedelta(minutes=random.randint(30, 110))

        rows.append(
            {
                "id": f"dlv-{i+1:04d}",
                "order_ref": f"SR-{city[:2].upper()}-{10000 + i}",
                "city": city,
                "status": status,
                "hub_id": HUBS[city],
                "promised_by": promised.isoformat(),
                "created_at": created.isoformat(),
                "last_hub_scan_at": last_hub.isoformat() if status != "created" else "",
                "customer_contacted_at": customer_contacted,
                "last_ops_reply_at": last_ops_reply,
                "customer_name": f"Customer {i + 1}",
                "tracking_note": "Call before delivery if possible." if i % 17 == 0 else "",
            }
        )

    fieldnames = list(rows[0].keys())
    with OUTPUT.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"Wrote {len(rows)} rows to {OUTPUT}")


if __name__ == "__main__":
    main()
    sys.exit(0)