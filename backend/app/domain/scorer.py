from datetime import datetime, timedelta

from app.domain.entities import Delivery, DeliveryStatus, ExceptionItem, ExceptionReason
from app.domain.rules import (
    AT_RISK_WINDOW,
    STUCK_THRESHOLD,
    WEIGHT_AT_RISK,
    WEIGHT_DELAYED,
    WEIGHT_ENQUIRY,
    WEIGHT_STUCK,
)


def _is_open(d: Delivery) -> bool:
    return d.status != DeliveryStatus.DELIVERED


class ExceptionScorer:
    """Rule-based exception detection — explainable, no ML required."""

    def __init__(self, now: datetime | None = None):
        self._now = now or datetime.now()

    def with_now(self, now: datetime) -> "ExceptionScorer":
        return ExceptionScorer(now=now)

    def score(self, delivery: Delivery) -> ExceptionItem | None:
        if not _is_open(delivery):
            return None

        reasons: list[ExceptionReason] = []
        explanations: list[str] = []
        priority = 0

        if self._now > delivery.promised_by:
            reasons.append(ExceptionReason.DELAYED)
            explanations.append("Past promised delivery window")
            priority += WEIGHT_DELAYED

        if delivery.status in (DeliveryStatus.IN_TRANSIT, DeliveryStatus.AT_HUB):
            remaining = delivery.promised_by - self._now
            if timedelta(0) < remaining <= AT_RISK_WINDOW:
                reasons.append(ExceptionReason.AT_RISK)
                explanations.append("SLA breach likely within 2 hours")
                priority += WEIGHT_AT_RISK

        if delivery.status == DeliveryStatus.IN_TRANSIT and delivery.last_hub_scan_at:
            stuck_for = self._now - delivery.last_hub_scan_at
            if stuck_for > STUCK_THRESHOLD:
                reasons.append(ExceptionReason.STUCK)
                explanations.append(f"In transit at hub {delivery.hub_id} for over 24h")
                priority += WEIGHT_STUCK

        if delivery.customer_contacted_at and not delivery.last_ops_reply_at:
            reasons.append(ExceptionReason.ENQUIRY_WAITING)
            explanations.append("Customer enquired; no ops reply logged")
            priority += WEIGHT_ENQUIRY

        if not reasons:
            return None

        return ExceptionItem(
            delivery=delivery,
            reasons=reasons,
            priority_score=priority,
            explanation=explanations,
        )

    def score_all(self, deliveries: list[Delivery]) -> list[ExceptionItem]:
        items = [ex for d in deliveries if (ex := self.score(d))]
        items.sort(key=lambda x: (-x.priority_score, x.delivery.promised_by))
        return items