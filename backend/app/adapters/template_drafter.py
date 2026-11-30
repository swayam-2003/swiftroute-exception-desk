from datetime import datetime

from app.domain.entities import Delivery, DeliveryStatus, ReplyDraft
from app.ports.drafter import IReplyDrafter

_TEMPLATES = {
    "neutral": (
        "Hi {name},\n\n"
        "Thanks for your patience regarding order {order_ref}.\n"
        "Current status: {status_label}.{hub_line}\n"
        "We expect delivery by {promised}.\n"
        "{note_line}\n"
        "— SwiftRoute Operations"
    ),
    "apologetic": (
        "Hi {name},\n\n"
        "I’m sorry for the delay on order {order_ref}.\n"
        "It is currently {status_label}.{hub_line}\n"
        "We’re prioritising it and aim to deliver by {promised}.\n"
        "{note_line}\n"
        "Thank you for bearing with us.\n"
        "— SwiftRoute Operations"
    ),
}

_STATUS_LABEL = {
    DeliveryStatus.CREATED: "being prepared at our warehouse",
    DeliveryStatus.AT_HUB: "at our local hub",
    DeliveryStatus.IN_TRANSIT: "in transit between hubs",
    DeliveryStatus.OUT_FOR_DELIVERY: "out for delivery today",
    DeliveryStatus.DELIVERED: "marked as delivered",
}


class TemplateReplyDrafter(IReplyDrafter):
    """Grounded replies: only facts present on the delivery record."""

    def draft(self, delivery: Delivery, tone: str = "neutral") -> ReplyDraft:
        tone_key = tone if tone in _TEMPLATES else "neutral"
        name = delivery.customer_name.strip() or "there"
        hub_line = f" Last scan: hub {delivery.hub_id}." if delivery.hub_id else ""
        note_line = delivery.tracking_note.strip() or "Reply here if you need anything else."
        promised = delivery.promised_by.strftime("%d %b %Y, %H:%M")
        text = _TEMPLATES[tone_key].format(
            name=name,
            order_ref=delivery.order_ref,
            status_label=_STATUS_LABEL.get(delivery.status, delivery.status.value),
            hub_line=hub_line,
            promised=promised,
            note_line=note_line,
        )
        return ReplyDraft(delivery_id=delivery.id, text=text, tone=tone_key)