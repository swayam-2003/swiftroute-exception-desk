from pydantic import BaseModel


class ExceptionReasonOut(BaseModel):
    code: str
    label: str


class DeliveryOut(BaseModel):
    id: str
    order_ref: str
    city: str
    status: str
    hub_id: str
    promised_by: str
    created_at: str
    customer_name: str
    tracking_note: str
    last_hub_scan_at: str | None = None
    customer_contacted_at: str | None = None
    last_ops_reply_at: str | None = None


class ExceptionItemOut(BaseModel):
    delivery: DeliveryOut
    reasons: list[str]
    priority_score: int
    explanation: list[str]


class SummaryOut(BaseModel):
    total: int
    exceptions: int
    on_track: int


class DraftRequest(BaseModel):
    tone: str = "neutral"


class DraftOut(BaseModel):
    delivery_id: str
    text: str
    tone: str


class IngestOut(BaseModel):
    count: int