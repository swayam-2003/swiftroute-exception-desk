from datetime import datetime

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile

from app.api.schemas import (
    DraftOut,
    DraftRequest,
    DeliveryOut,
    ExceptionItemOut,
    IngestOut,
    SummaryOut,
)
from app.domain.entities import Delivery, ExceptionItem
from app.deps import get_desk, get_ingest
from app.services.exception_desk import ExceptionDeskService
from app.services.ingest import IngestService

router = APIRouter()


def _delivery_out(d: Delivery) -> DeliveryOut:
    def iso(dt: datetime | None) -> str | None:
        return dt.isoformat() if dt else None

    return DeliveryOut(
        id=d.id,
        order_ref=d.order_ref,
        city=d.city,
        status=d.status.value,
        hub_id=d.hub_id,
        promised_by=d.promised_by.isoformat(),
        created_at=d.created_at.isoformat(),
        customer_name=d.customer_name,
        tracking_note=d.tracking_note,
        last_hub_scan_at=iso(d.last_hub_scan_at),
        customer_contacted_at=iso(d.customer_contacted_at),
        last_ops_reply_at=iso(d.last_ops_reply_at),
    )


def _exception_out(item: ExceptionItem) -> ExceptionItemOut:
    return ExceptionItemOut(
        delivery=_delivery_out(item.delivery),
        reasons=[r.value for r in item.reasons],
        priority_score=item.priority_score,
        explanation=item.explanation,
    )


@router.get("/health")
def health():
    return {"status": "ok"}


@router.get("/stats/summary", response_model=SummaryOut)
def summary(desk: ExceptionDeskService = Depends(get_desk)):
    return SummaryOut(**desk.summary())


@router.get("/deliveries/exceptions", response_model=list[ExceptionItemOut])
def list_exceptions(
    limit: int = Query(50, ge=1, le=200),
    city: str | None = None,
    desk: ExceptionDeskService = Depends(get_desk),
):
    return [_exception_out(x) for x in desk.list_exceptions(limit=limit, city=city)]


@router.get("/deliveries/{delivery_id}", response_model=DeliveryOut)
def get_delivery(delivery_id: str, desk: ExceptionDeskService = Depends(get_desk)):
    d = desk.get_delivery(delivery_id)
    if not d:
        raise HTTPException(status_code=404, detail="Delivery not found")
    return _delivery_out(d)


@router.post("/deliveries/{delivery_id}/draft-reply", response_model=DraftOut)
def draft_reply(
    delivery_id: str,
    body: DraftRequest,
    desk: ExceptionDeskService = Depends(get_desk),
):
    draft = desk.draft_reply(delivery_id, tone=body.tone)
    if not draft:
        raise HTTPException(status_code=404, detail="Delivery not found")
    return DraftOut(delivery_id=draft.delivery_id, text=draft.text, tone=draft.tone)


@router.post("/ingest/csv", response_model=IngestOut)
async def ingest_csv(
    file: UploadFile = File(...),
    ingest: IngestService = Depends(get_ingest),
):
    raw = await file.read()
    try:
        count = ingest.ingest_csv(raw)
    except (KeyError, ValueError) as e:
        raise HTTPException(status_code=400, detail=f"Invalid CSV: {e}") from e
    return IngestOut(count=count)