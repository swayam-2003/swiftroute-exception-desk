from app.domain.entities import Delivery, ExceptionItem, ReplyDraft
from app.domain.scorer import ExceptionScorer
from app.ports.drafter import IReplyDrafter
from app.ports.repositories import IDeliveryRepository


class ExceptionDeskService:
    def __init__(
        self,
        repo: IDeliveryRepository,
        drafter: IReplyDrafter,
        scorer: ExceptionScorer | None = None,
    ):
        self._repo = repo
        self._drafter = drafter
        self._scorer = scorer or ExceptionScorer()

    def summary(self) -> dict:
        deliveries = self._repo.list_all()
        exceptions = self._scorer.score_all(deliveries)
        return {
            "total": len(deliveries),
            "exceptions": len(exceptions),
            "on_track": len(deliveries) - len(exceptions),
        }

    def list_exceptions(self, limit: int = 50, city: str | None = None) -> list[ExceptionItem]:
        deliveries = self._repo.list_all()
        if city:
            deliveries = [d for d in deliveries if d.city.lower() == city.lower()]
        items = self._scorer.score_all(deliveries)
        return items[:limit]

    def get_delivery(self, delivery_id: str) -> Delivery | None:
        return self._repo.get_by_id(delivery_id)

    def draft_reply(self, delivery_id: str, tone: str = "neutral") -> ReplyDraft | None:
        delivery = self._repo.get_by_id(delivery_id)
        if not delivery:
            return None
        return self._drafter.draft(delivery, tone=tone)