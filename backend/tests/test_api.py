from datetime import datetime
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.adapters.in_memory_repo import InMemoryDeliveryRepository
from app.adapters.template_drafter import TemplateReplyDrafter
from app.deps import get_desk, get_ingest, get_repository
from app.domain.entities import Delivery, DeliveryStatus
from app.domain.scorer import ExceptionScorer
from app.main import create_app
from app.services.exception_desk import ExceptionDeskService
from app.services.ingest import IngestService


@pytest.fixture
def client():
    repo = InMemoryDeliveryRepository()
    now = datetime(2026, 11, 30, 10, 0)
    repo.replace_all(
        [
            Delivery(
                id="dlv-1",
                order_ref="SR-1",
                city="Bridgewater",
                status=DeliveryStatus.IN_TRANSIT,
                hub_id="BW-01",
                promised_by=datetime(2026, 11, 30, 8, 0),
                created_at=datetime(2026, 11, 29, 9, 0),
                customer_name="Sam",
            )
        ]
    )
    desk = ExceptionDeskService(repo, TemplateReplyDrafter(), ExceptionScorer(now=now))
    ingest = IngestService(repo)

    app = create_app()

    def _repo():
        return repo

    app.dependency_overrides[get_repository] = _repo
    app.dependency_overrides[get_desk] = lambda: desk
    app.dependency_overrides[get_ingest] = lambda: ingest

    with TestClient(app) as c:
        yield c

    app.dependency_overrides.clear()


def test_health(client):
    assert client.get("/health").json()["status"] == "ok"


def test_exceptions_and_draft(client):
    ex = client.get("/deliveries/exceptions").json()
    assert len(ex) == 1
    draft = client.post("/deliveries/dlv-1/draft-reply", json={"tone": "apologetic"}).json()
    assert "SR-1" in draft["text"]


def test_ingest_csv(client, tmp_path: Path):
    csv_path = Path(__file__).resolve().parents[2] / "data" / "deliveries.csv"
    if not csv_path.is_file():
        pytest.skip("seed csv missing")
    data = csv_path.read_bytes()
    r = client.post(
        "/ingest/csv",
        files={"file": ("deliveries.csv", data, "text/csv")},
    )
    assert r.status_code == 200
    assert r.json()["count"] == 500
    summary = client.get("/stats/summary").json()
    assert summary["total"] == 500