from datetime import datetime, timedelta

from app.domain.entities import Delivery, DeliveryStatus
from app.domain.scorer import ExceptionScorer


def _delivery(**kwargs) -> Delivery:
    defaults = dict(
        id="x",
        order_ref="SR-1",
        city="Bridgewater",
        status=DeliveryStatus.IN_TRANSIT,
        hub_id="BW-01",
        promised_by=datetime(2026, 11, 30, 12, 0),
        created_at=datetime(2026, 11, 29, 12, 0),
    )
    defaults.update(kwargs)
    return Delivery(**defaults)


def test_delivered_not_exception():
    now = datetime(2026, 11, 30, 14, 0)
    d = _delivery(status=DeliveryStatus.DELIVERED, promised_by=datetime(2026, 11, 29, 8, 0))
    assert ExceptionScorer(now=now).score(d) is None


def test_delayed_flags():
    now = datetime(2026, 11, 30, 14, 0)
    d = _delivery(promised_by=datetime(2026, 11, 30, 10, 0))
    ex = ExceptionScorer(now=now).score(d)
    assert ex is not None
    assert "delayed" in [r.value for r in ex.reasons]


def test_at_risk_within_two_hours():
    now = datetime(2026, 11, 30, 10, 0)
    d = _delivery(promised_by=now + timedelta(hours=1, minutes=30))
    ex = ExceptionScorer(now=now).score(d)
    assert ex is not None
    assert "at_risk" in [r.value for r in ex.reasons]


def test_enquiry_waiting_highest_weight():
    now = datetime(2026, 11, 30, 14, 0)
    delayed = _delivery(promised_by=datetime(2026, 11, 30, 8, 0))
    enquiry = _delivery(
        promised_by=datetime(2026, 11, 30, 20, 0),
        customer_contacted_at=now - timedelta(hours=1),
    )
    items = ExceptionScorer(now=now).score_all([delayed, enquiry])
    assert items[0].delivery.id == enquiry.id


def test_stuck_in_transit():
    now = datetime(2026, 11, 30, 14, 0)
    d = _delivery(
        last_hub_scan_at=now - timedelta(hours=30),
        promised_by=now + timedelta(days=1),
    )
    ex = ExceptionScorer(now=now).score(d)
    assert ex is not None
    assert "stuck" in [r.value for r in ex.reasons]