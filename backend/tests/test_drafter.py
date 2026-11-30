from datetime import datetime

from app.adapters.template_drafter import TemplateReplyDrafter
from app.domain.entities import Delivery, DeliveryStatus


def test_draft_includes_order_ref_only():
    d = Delivery(
        id="dlv-1",
        order_ref="SR-BW-10001",
        city="Bridgewater",
        status=DeliveryStatus.IN_TRANSIT,
        hub_id="BW-01",
        promised_by=datetime(2026, 11, 30, 18, 0),
        created_at=datetime(2026, 11, 29, 10, 0),
        customer_name="Alex",
    )
    text = TemplateReplyDrafter().draft(d, tone="neutral").text
    assert "SR-BW-10001" in text
    assert "Alex" in text
    assert "FAKE-TRACK" not in text