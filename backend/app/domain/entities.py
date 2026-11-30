from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional


class DeliveryStatus(str, Enum):
    CREATED = "created"
    AT_HUB = "at_hub"
    IN_TRANSIT = "in_transit"
    OUT_FOR_DELIVERY = "out_for_delivery"
    DELIVERED = "delivered"


class ExceptionReason(str, Enum):
    DELAYED = "delayed"
    AT_RISK = "at_risk"
    STUCK = "stuck"
    ENQUIRY_WAITING = "enquiry_waiting"


@dataclass
class Delivery:
    id: str
    order_ref: str
    city: str
    status: DeliveryStatus
    hub_id: str
    promised_by: datetime
    created_at: datetime
    last_hub_scan_at: Optional[datetime] = None
    customer_contacted_at: Optional[datetime] = None
    last_ops_reply_at: Optional[datetime] = None
    customer_name: str = ""
    tracking_note: str = ""


@dataclass
class ExceptionItem:
    delivery: Delivery
    reasons: list[ExceptionReason] = field(default_factory=list)
    priority_score: int = 0
    explanation: list[str] = field(default_factory=list)


@dataclass
class ReplyDraft:
    delivery_id: str
    text: str
    tone: str