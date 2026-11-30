import os
from datetime import datetime
from functools import lru_cache
from pathlib import Path

from fastapi import Depends

from app.adapters.csv_parser import parse_deliveries_csv
from app.adapters.in_memory_repo import InMemoryDeliveryRepository
from app.adapters.llm_drafter import LlmReplyDrafter
from app.adapters.sqlite_repo import SqliteDeliveryRepository
from app.domain.scorer import ExceptionScorer
from app.ports.drafter import IReplyDrafter
from app.ports.repositories import IDeliveryRepository
from app.services.exception_desk import ExceptionDeskService
from app.services.ingest import IngestService

_DEFAULT_DATA = Path(__file__).resolve().parents[2] / "data"
DATA_DIR = Path(os.environ.get("SWIFTROUTE_DATA_DIR", _DEFAULT_DATA))
DATA_CSV = DATA_DIR / "deliveries.csv"
DATA_DB = DATA_DIR / "swiftroute.db"
USE_SQLITE = False  # toggled via env in main bootstrap


@lru_cache
def get_repository() -> IDeliveryRepository:
    if USE_SQLITE:
        return SqliteDeliveryRepository(DATA_DB)
    return InMemoryDeliveryRepository()


@lru_cache
def get_drafter() -> IReplyDrafter:
    return LlmReplyDrafter()


@lru_cache
def get_scorer() -> ExceptionScorer:
    raw = os.environ.get("SWIFTROUTE_REFERENCE_NOW", "2026-11-30T10:00:00").strip()
    if raw:
        return ExceptionScorer(now=datetime.fromisoformat(raw))
    return ExceptionScorer()


def bootstrap_from_csv(repo: IDeliveryRepository) -> None:
    if not DATA_CSV.is_file():
        return
    if repo.list_all():
        return
    content = DATA_CSV.read_text(encoding="utf-8")
    deliveries = parse_deliveries_csv(content)
    repo.replace_all(deliveries)


def get_desk(
    repo: IDeliveryRepository = Depends(get_repository),
    drafter: IReplyDrafter = Depends(get_drafter),
    scorer: ExceptionScorer = Depends(get_scorer),
) -> ExceptionDeskService:
    return ExceptionDeskService(repo, drafter, scorer)


def get_ingest(
    repo: IDeliveryRepository = Depends(get_repository),
) -> IngestService:
    return IngestService(repo)